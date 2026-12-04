"""Validated, versioned mutations for assignments and Outlook demo links."""
from . import repository as repo
from .timeutil import duration, from_form, stamp

KINDS = {"consulting": "Beratung", "customer": "Kundentermin", "travel": "Reise", "block": "Sperrzeit", "absence": "Abwesenheit"}
STATUSES = {"confirmed": "Bestätigt", "tentative": "Vorläufig", "cancelled": "Storniert", "declined": "Abgelehnt"}
LOCATIONS = {"remote": "Remote", "onsite": "Vor Ort", "unknown": "Ungeklärt"}


def selected_id(db, table, value, *, required=False):
    if not value and not required:
        return None
    try:
        key = int(value)
    except (TypeError, ValueError):
        raise ValueError("Bitte eine gültige Auswahl treffen.") from None
    if not db.execute(f"SELECT 1 FROM {table} WHERE id = ?", (key,)).fetchone():
        raise ValueError("Die Auswahl ist nicht mehr verfügbar.")
    return key


def choose(value, options):
    if value not in options:
        raise ValueError("Bitte eine gültige Auswahl treffen.")
    return value


def version_of(form):
    try:
        return int(form.get("version", ""))
    except ValueError:
        raise ValueError("Die Bearbeitungsversion fehlt. Bitte die Seite erneut öffnen.") from None


def save_assignment(db, form, existing=None):
    title = form.get("title", "").strip()
    if not title or len(title) > 160:
        raise ValueError("Bitte einen Titel mit höchstens 160 Zeichen eingeben.")
    start, end = from_form(form.get("starts")), from_form(form.get("ends"))
    if not 0 < duration(start, end) <= 1440:
        raise ValueError("Das Ende muss nach dem Beginn liegen. Ein Einsatz darf höchstens 24 Stunden dauern.")
    employee_id = selected_id(db, "employee", form.get("employee_id"), required=True)
    project_id = selected_id(db, "project", form.get("project_id"))
    kind = choose(form.get("kind"), KINDS.keys() - {"absence"})
    status = choose(form.get("status"), STATUSES)
    location = choose(form.get("location"), LOCATIONS)
    task_id = selected_id(db, "task", form.get("task_id"))
    travel_for = selected_id(db, "assignment", form.get("travel_for"))
    if task_id and db.execute("SELECT project_id FROM task WHERE id = ?", (task_id,)).fetchone()[0] != project_id:
        raise ValueError("Die Aufgabe gehört zu einem anderen Auftrag.")
    if kind == "block" and (project_id or task_id):
        raise ValueError("Eine Sperrzeit darf keinem Auftrag oder keiner Aufgabe zugeordnet werden.")
    if travel_for:
        target = db.execute("SELECT * FROM assignment WHERE id = ?", (travel_for,)).fetchone()
        if (kind != "travel" or target["kind"] not in {"customer", "consulting"}
                or target["employee_id"] != employee_id or target["project_id"] != project_id
                or (existing and target["id"] == existing["id"])):
            raise ValueError("Die Reise muss zu einem Termin derselben Person und desselben Auftrags gehören.")
    values = (employee_id, project_id, task_id, travel_for, title, stamp(start), stamp(end), kind, status, location)
    if existing is None:
        return db.execute("""
            INSERT INTO assignment (employee_id, project_id, task_id, travel_for, title, starts, ends, kind, status, location)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, values).lastrowid

    calendar_link = db.execute("""
        SELECT ev.*, cp.employee_id FROM calendar_person cp
        JOIN calendar_event ev ON ev.id = cp.event_id WHERE cp.assignment_id = ?
    """, (existing["id"],)).fetchone()
    if calendar_link and (kind not in {"consulting", "customer"} or employee_id != calendar_link["employee_id"]
                          or project_id != calendar_link["project_id"]):
        raise ValueError("Bitte zuerst die Outlook-Verknüpfung bearbeiten.")
    child_travel = db.execute("SELECT 1 FROM assignment WHERE travel_for = ?", (existing["id"],)).fetchone()
    if child_travel and (kind not in {"consulting", "customer"} or employee_id != existing["employee_id"]
                         or project_id != existing["project_id"]):
        raise ValueError("Bitte zuerst die zugehörigen Reisen bearbeiten.")
    event_travel = db.execute("SELECT 1 FROM calendar_travel WHERE assignment_id = ?", (existing["id"],)).fetchone()
    if event_travel and (kind != "travel" or employee_id != existing["employee_id"]
                         or project_id != existing["project_id"]):
        raise ValueError("Bitte zuerst die Reiseverknüpfung im Kalender bearbeiten.")
    result = db.execute("""
        UPDATE assignment SET employee_id = ?, project_id = ?, task_id = ?, travel_for = ?, title = ?,
            starts = ?, ends = ?, kind = ?, status = ?, location = ?, version = version + 1
        WHERE id = ? AND version = ?
    """, (*values, existing["id"], version_of(form)))
    if result.rowcount != 1:
        raise ValueError("Dieser Einsatz wurde inzwischen geändert. Bitte neu laden.")
    return existing["id"]


def save_calendar(db, event, form):
    project_id = selected_id(db, "project", form.get("project_id"))
    participants = repo.rows(db, "SELECT * FROM calendar_person WHERE event_id = ?", (event["id"],))
    links = []
    travels = []
    for person in participants:
        employee_id = person["employee_id"]
        key = selected_id(db, "assignment", form.get(f"link_{employee_id}"))
        if key:
            target = db.execute("SELECT * FROM assignment WHERE id = ?", (key,)).fetchone()
            chosen = db.execute("SELECT event_id FROM calendar_person WHERE assignment_id = ?", (key,)).fetchone()
            if (target["kind"] not in {"consulting", "customer"} or target["employee_id"] != employee_id
                    or target["starts"] != event["starts"] or target["ends"] != event["ends"]
                    or (chosen and chosen["event_id"] != event["id"])
                    or target["project_id"] != project_id):
                raise ValueError("Zur Verknüpfung müssen Person, Zeitraum und Auftrag übereinstimmen.")
        links.append((key, event["id"], employee_id))

        travel_key = selected_id(db, "assignment", form.get(f"travel_{employee_id}"))
        if travel_key:
            travel = db.execute("SELECT * FROM assignment WHERE id = ?", (travel_key,)).fetchone()
            attached = db.execute("SELECT event_id FROM calendar_travel WHERE assignment_id = ?", (travel_key,)).fetchone()
            if (travel["kind"] != "travel" or travel["employee_id"] != employee_id
                    or travel["project_id"] != project_id or (attached and attached["event_id"] != event["id"])
                    or (travel["travel_for"] is not None and travel["travel_for"] != key)):
                raise ValueError("Die Reise muss zur ausgewählten Person und zum Auftrag gehören.")
            travels.append((event["id"], employee_id, travel_key))

    result = db.execute("UPDATE calendar_event SET project_id = ?, version = version + 1 WHERE id = ? AND version = ?",
                        (project_id, event["id"], version_of(form)))
    if result.rowcount != 1:
        raise ValueError("Dieser Termin wurde inzwischen geändert. Bitte neu laden.")
    db.executemany("UPDATE calendar_person SET assignment_id = ? WHERE event_id = ? AND employee_id = ?", links)
    db.execute("DELETE FROM calendar_travel WHERE event_id = ?", (event["id"],))
    db.executemany("INSERT INTO calendar_travel VALUES (?, ?, ?)", travels)
