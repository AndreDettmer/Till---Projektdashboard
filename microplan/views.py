from datetime import date, datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import secrets
from time import time

from flask import (Blueprint, abort, current_app, flash, redirect, render_template, request, send_file, session, url_for)

from . import edits, imports, planning, repository as repo
from .db import get_db, transaction
from .timeutil import DAY, BERLIN, hour_input, now, parse, stamp, today

bp = Blueprint("web", __name__)


@bp.app_context_processor
def labels():
    return dict(kinds=edits.KINDS, statuses=edits.STATUSES, locations=edits.LOCATIONS)


@bp.app_errorhandler(400)
@bp.app_errorhandler(404)
@bp.app_errorhandler(413)
def page_error(error):
    return render_template("error.html", title="Seite nicht verfügbar" if error.code == 404 else
                           "Anfrage konnte nicht verarbeitet werden", message=error.description), error.code


def one(db, table, key):
    row = db.execute(f"SELECT * FROM {table} WHERE id = ?", (key,)).fetchone()
    if row is None:
        abort(404, description="Dieser Eintrag wurde nicht gefunden.")
    return dict(row)


def day_input(value, default):
    try:
        parsed = default
        if value:
            value = value.strip()
            parsed = datetime.strptime(value, "%d.%m.%Y").date() if "." in value else date.fromisoformat(value)
        if not 1900 <= parsed.year <= 2200:
            raise ValueError
        return parsed
    except ValueError:
        raise ValueError("Bitte ein gültiges Datum zwischen 1900 und 2200 angeben.") from None


def monday(day):
    return day - day.weekday() * DAY


def period():
    default = monday(today())
    start = day_input(request.args.get("start"), default)
    end = day_input(request.args.get("end"), start + 55 * DAY) + DAY
    if not 0 < (end - start).days <= 366:
        raise ValueError("Der Zeitraum muss zwischen einem und 366 Tagen umfassen.")
    return start, end


def filters(db):
    people = repo.employees(db)
    teams = repo.rows(db, "SELECT * FROM team ORDER BY name")
    team_id = edits.selected_id(db, "team", request.args.get("team"))
    employee_id = edits.selected_id(db, "employee", request.args.get("employee"))
    selected = [person for person in people if (not team_id or person["team_id"] == team_id)
                and (not employee_id or person["id"] == employee_id)]
    return dict(people=people, teams=teams, team_id=team_id, employee_id=employee_id, selected=selected)


def warn_sources(db):
    return [source for source in repo.sources(db) if source["error"]]


def assigned_budgets(db, start, end):
    budgets = planning.project_budgets(db, now(), start, end)
    by_id = {p["id"]: p for p in budgets}
    by_person = {}
    for link in repo.rows(db, "SELECT DISTINCT employee_id, project_id FROM project_employee"):
        by_person.setdefault(link["employee_id"], []).append(by_id[link["project_id"]])
    return budgets, by_person


@bp.get("/jahr")
def year_view():
    db = get_db()
    try:
        config = filters(db)
        year = int(request.args.get("year", today().year))
        if not 1900 <= year <= 2200:
            raise ValueError("Jahr außerhalb des gültigen Bereichs.")
    except ValueError:
        abort(400, description="Bitte ein Jahr zwischen 1900 und 2200 wählen.")
    boundaries = [date(year, m, 1) for m in range(1, 13)] + [date(year + 1, 1, 1)]
    months = [(a, b - DAY) for a, b in zip(boundaries, boundaries[1:])]
    plan = planning.daily_plan(db, config["selected"], boundaries[0], boundaries[-1])
    grid = []
    for person in config["selected"]:
        days = plan[person["id"]]
        cells = []
        for first, last in months:
            part = days[(first - boundaries[0]).days:(last - boundaries[0]).days + 1]
            cells.append(planning.team_summary([planning.person_summary([d]) for d in part]))
        grid.append((person, cells))
    budgets, by_person = assigned_budgets(db, boundaries[0], boundaries[-1])
    visible = {p["id"] for employee in config["selected"] for p in by_person.get(employee["id"], [])}
    projects = [p for p in budgets if p["starts"] < boundaries[-1].isoformat()
                and p["ends"] >= boundaries[0].isoformat()
                and (not (config["team_id"] or config["employee_id"]) or p["id"] in visible)]
    return render_template("year.html", title="Jahresübersicht", year=year, months=months, grid=grid,
                           projects=projects, stale=warn_sources(db), **config)


@bp.get("/")
def overview():
    db = get_db()
    try:
        config = filters(db)
        start, end = period()
    except ValueError as error:
        abort(400, description=str(error))
    weeks = []
    cursor = start
    while cursor < end:
        stop = min(end, monday(cursor) + 7 * DAY)
        weeks.append(dict(start=cursor, end=stop - DAY, offset=(cursor - start).days, length=(stop - cursor).days))
        cursor = stop
    plan = planning.daily_plan(db, config["selected"], start, end)
    grid = []
    for person in config["selected"]:
        days = plan[person["id"]]
        grid.append((person, [planning.person_summary(days[w["offset"]:w["offset"] + w["length"]]) for w in weeks]))
    totals = [planning.team_summary([cells[i] for _, cells in grid]) for i in range(len(weeks))]
    summary = planning.team_summary([cell for _, cells in grid for cell in cells])
    return render_template("overview.html", title="Kapazitätsplanung", start=start, end=end - DAY, weeks=weeks,
                           grid=grid, totals=totals, summary=summary, stale=warn_sources(db),
                           by_person=assigned_budgets(db, start, end)[1], **config)


@bp.get("/woche")
def week_detail():
    db = get_db()
    try:
        config = filters(db)
        start = day_input(request.args.get("start"), monday(today()))
        end = day_input(request.args.get("end"), monday(start) + 6 * DAY) + DAY
        if not 0 < (end - start).days <= 7:
            raise ValueError("Für die Wochenansicht sind bis zu sieben Tage möglich.")
    except ValueError as error:
        abort(400, description=str(error))
    plan = planning.daily_plan(db, config["selected"], start, end)
    return render_template("week.html", title="Wochendetails", start=start, end=end - DAY,
                           plan=plan, stale=warn_sources(db), **config)


@bp.get("/tag")
def day_plan():
    db = get_db()
    try:
        config = filters(db)
        default = date.fromisoformat(db.execute("SELECT value FROM setting WHERE name = 'demo_seeded'").fetchone()[0])
        day = day_input(request.args.get("day"), max(today(), default))
    except ValueError as error:
        abort(400, description=str(error))
    plan = planning.daily_plan(db, config["selected"], day, day + DAY)
    return render_template("day.html", title="Tagesplanung", day=day, previous=day - DAY, next_day=day + DAY,
                           plan=plan, stale=warn_sources(db), **config)


@bp.route("/einsaetze/neu", methods=["GET", "POST"])
@bp.route("/einsaetze/<int:key>", methods=["GET", "POST"])
def assignment(key=None):
    db = get_db()
    old = one(db, "assignment", key) if key else None
    if request.method == "POST":
        try:
            with transaction(db):
                edits.save_assignment(db, request.form, old)
        except ValueError as error:
            flash(str(error), "error")
        else:
            flash("Einsatz gespeichert.")
            at = edits.from_form(request.form["starts"]).astimezone(BERLIN).date()
            return redirect(url_for("web.day_plan", day=at))
    values = dict(old or {})
    if old:
        for field in ("starts", "ends"):
            values[field] = parse(old[field]).astimezone(BERLIN).strftime("%d.%m.%Y %H:%M")
    else:
        try:
            date_value = day_input(request.args.get("day"), today())
        except ValueError as error:
            abort(400, description=str(error))
        values.update(starts=f"{date_value:%d.%m.%Y} 09:00", ends=f"{date_value:%d.%m.%Y} 10:00", kind="consulting",
                      status="confirmed", location="unknown", employee_id=request.args.get("employee", type=int))
        if task_key := request.args.get("task", type=int):
            task = one(db, "task", task_key)
            values.update(task_id=task_key, project_id=task["project_id"], title=task["title"])
    if request.method == "POST":
        for field in ("employee_id", "project_id", "task_id", "travel_for"):
            values[field] = request.form.get(field, type=int)
        for field in ("title", "starts", "ends", "kind", "status", "location"):
            values[field] = request.form.get(field, "")
        values["version"] = request.form.get("version")
    return render_template("assignment.html", title="Einsatz bearbeiten" if old else "Einsatz planen",
                           values=values, people=repo.employees(db), projects=repo.projects(db),
                           tasks=repo.rows(db, "SELECT * FROM task ORDER BY title"),
                           targets=repo.rows(db, """
                               SELECT a.*, e.name AS employee FROM assignment a JOIN employee e ON e.id = a.employee_id
                               WHERE a.kind IN ('customer', 'consulting') AND a.id != ? ORDER BY a.starts
                           """, (key or 0,))), (400 if request.method == "POST" else 200)


@bp.get("/projekte")
def projects_view():
    db = get_db()
    try:
        start, end = period()
    except ValueError as error:
        abort(400, description=str(error))
    budgets = planning.project_budgets(db, now(), start, end)
    return render_template("projects.html", title="Projektplanung", budgets=budgets,
                           start=start, end=end - DAY, stale=warn_sources(db))


@bp.post("/projekte/<int:key>/restschaetzung")
def estimate(key):
    db = get_db()
    one(db, "project", key)
    try:
        amount = hour_input(request.form.get("hours"))
        comment = request.form.get("comment", "").strip()
        if len(comment) > 500:
            raise ValueError("Der Kommentar darf höchstens 500 Zeichen umfassen.")
        with transaction(db):
            db.execute("INSERT INTO estimate (project_id, minutes, recorded_at, comment) VALUES (?, ?, ?, ?)",
                       (key, amount, stamp(now()), comment))
        flash("Restschätzung gespeichert.")
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("web.projects_view", start=request.form.get("start"), end=request.form.get("end"), _anchor=f"projekt-{key}"))


@bp.get("/aufgaben")
def tasks_view():
    db = get_db()
    project_id = request.args.get("project", type=int)
    query = """
        SELECT t.*, p.eo_key FROM task t JOIN project p ON p.id = t.project_id
        WHERE (? IS NULL OR t.project_id = ?) ORDER BY t.due IS NULL, t.due, t.title
    """
    tasks = repo.rows(db, query, (project_id, project_id))
    people = {person["id"]: person["name"] for person in repo.employees(db)}
    owners = {}
    for link in repo.rows(db, "SELECT * FROM task_employee ORDER BY employee_id"):
        owners.setdefault(link["task_id"], []).append(people[link["employee_id"]])
    return render_template("tasks.html", title="Aufgaben & Fristen", tasks=tasks, owners=owners,
                           project_id=project_id, projects=repo.projects(db))


@bp.route("/aufgaben/<int:key>", methods=["GET", "POST"])
def task_edit(key):
    db = get_db()
    task = one(db, "task", key)
    values = imports.task_state(db, task)
    error = None
    if request.method == "POST":
        values = {field: request.form.get(field, "").strip() for field in imports.FIELDS}
        values["people_ids"] = request.form.getlist("people_ids", type=int)
        try:
            if not values["title"] or any(len(value or "") > 2000 for field, value in values.items() if field != "people_ids"):
                raise ValueError("Bitte einen Titel eingeben und je Feld maximal 2.000 Zeichen verwenden.")
            values["due"] = imports.read_date(values["due"])
            edits.choose(values["status"], imports.STATUSES)
            if not set(values["people_ids"]) <= {p["id"] for p in repo.employees(db)}:
                raise ValueError("Ungültige Mitarbeiterzuordnung.")
            with transaction(db):
                if one(db, "task", key)["version"] != edits.version_of(request.form):
                    raise ValueError("Diese Aufgabe wurde inzwischen geändert. Bitte neu laden.")
                imports.write_task(db, task["project_id"], key, values, sorted(set(values["people_ids"])), task["source"])
            flash("Aufgabe gespeichert.")
            return redirect(url_for("web.tasks_view"))
        except ValueError as exc:
            error = str(exc)
    return render_template("task_edit.html", title="Aufgabe bearbeiten", values=values, task=task,
                           version=request.form.get("version", task["version"]), choices=imports.STATUSES,
                           people=repo.employees(db), error=error), (400 if error else 200)


@bp.route("/monat", methods=["GET", "POST"])
def month():
    db = get_db()
    try:
        config = filters(db)
        value = request.values.get("month", today().strftime("%Y-%m"))
        start = day_input("01." + value if "." in value else value + "-01", today().replace(day=1))
        value = start.strftime("%Y-%m")
        end = (start.replace(day=28) + 4 * DAY).replace(day=1)
    except ValueError as error:
        abort(400, description=str(error))
    if request.method == "POST":
        try:
            minutes = hour_input(request.form.get("consulting_day"))
            if not 0 < minutes <= 1440:
                raise ValueError("Ein Beratungstag muss zwischen einer Minute und 24 Stunden umfassen.")
            with transaction(db):
                db.execute("UPDATE setting SET value = ? WHERE name = 'consulting_day'", (str(minutes),))
            flash("Beratungstag gespeichert.")
        except ValueError as error:
            flash(str(error), "error")
        return redirect(url_for("web.month", month=value, team=config["team_id"], employee=config["employee_id"]))
    unit = int(db.execute("SELECT value FROM setting WHERE name = 'consulting_day'").fetchone()[0])
    plan = planning.daily_plan(db, config["selected"], start, end)
    summary = [(p, planning.person_summary(plan[p["id"]])) for p in config["selected"]]
    model_options = []
    for person in config["selected"]:
        used = {day["model"]["id"]: day["model"] for day in plan[person["id"]] if day["model"]}
        model_options.extend(dict(model, name=person["name"]) for model in used.values())
    return render_template("month.html", title="Monatsübersicht", month=value, month_label=start.strftime("%m.%Y"), unit=unit,
                           summary=summary, models=model_options, regions=REGIONS, stale=warn_sources(db), **config)


@bp.get("/klaerung")
def issues():
    db = get_db()
    start, end = monday(today()), monday(today()) + 56 * DAY
    plan = planning.daily_plan(db, repo.employees(db), start, end)
    missing = [dict(p, count=sum(d["model"] is None for d in plan[p["id"]]))
               for p in repo.employees(db) if any(d["model"] is None for d in plan[p["id"]])]
    entries = [item for item in repo.time_data(db, start, end)
               if item["status"] in {"confirmed", "tentative"} and item["kind"] in {"customer", "consulting"}
               and (item["project_id"] is None or (item["kind"] == "customer" and
                    (item["location"] == "unknown" or (item["location"] == "onsite" and not item["has_travel"]))))]
    conflicts = repo.rows(db, """
        SELECT pos.*, r.source_key, p.eo_key FROM import_position pos
        JOIN import_run r ON r.id = pos.run_id JOIN project p ON p.id = r.project_id
        WHERE pos.message IS NOT NULL AND r.id = (
            SELECT MAX(latest.id) FROM import_run latest
            WHERE latest.project_id = r.project_id AND latest.source_key = r.source_key
        ) ORDER BY r.id DESC, pos.row_number
    """)
    names = {p["id"]: p["name"] for p in repo.employees(db)}
    return render_template("issues.html", title="Klärungsliste", stale=warn_sources(db), missing=missing,
                           entries=entries, conflicts=conflicts, names=names, start=start, end=end - DAY)


@bp.get("/kalender")
def calendar():
    db = get_db()
    people = {p["id"]: p for p in repo.employees(db)}
    participants = {}
    for row in repo.rows(db, "SELECT * FROM calendar_person"):
        participants.setdefault(row["event_id"], []).append(dict(row, name=people[row["employee_id"]]["name"]))
    return render_template("calendar.html", title="Outlook-Demokalender", events=repo.events(db),
                           participants=participants, projects={p["id"]: p for p in repo.projects(db)})


@bp.route("/kalender/<int:key>", methods=["GET", "POST"])
def event_edit(key):
    db = get_db()
    event = one(db, "calendar_event", key)
    if request.method == "POST":
        try:
            with transaction(db):
                edits.save_calendar(db, event, request.form)
            flash("Kalenderzuordnung gespeichert.")
            return redirect(url_for("web.calendar"))
        except ValueError as error:
            flash(str(error), "error")
    participants = repo.rows(db, """
        SELECT cp.*, e.name, ct.assignment_id AS travel_id FROM calendar_person cp
        JOIN employee e ON e.id = cp.employee_id
        LEFT JOIN calendar_travel ct ON ct.event_id = cp.event_id AND ct.employee_id = cp.employee_id
        WHERE cp.event_id = ? ORDER BY e.name
    """, (key,))
    assignments = repo.rows(db, """
        SELECT a.*, p.eo_key FROM assignment a LEFT JOIN project p ON p.id = a.project_id
        WHERE (a.kind IN ('customer', 'consulting') AND a.starts = ? AND a.ends = ?) OR a.kind = 'travel'
        ORDER BY a.starts
    """, (event["starts"], event["ends"]))
    return render_template("event_edit.html", title="Kalendertermin zuordnen", event=event,
                           participants=participants, assignments=assignments, projects=repo.projects(db)), (
                               400 if request.method == "POST" else 200
                           )


@bp.get("/import/beispiel.xlsx")
def example():
    return send_file(imports.demo_workbook(), as_attachment=True, download_name="microPLAN-Projektplan-Demo.xlsx",
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


@bp.route("/import", methods=["GET", "POST"])
def import_view():
    db = get_db()
    if request.method == "POST":
        try:
            project_id = edits.selected_id(db, "project", request.form.get("project_id"), required=True)
            source_key = request.form.get("source_key", "").strip()
            if not 0 < len(source_key) <= 80:
                raise ValueError("Bitte einen stabilen Plannamen mit bis zu 80 Zeichen angeben.")
            file = request.files.get("workbook")
            if not file or not file.filename.lower().endswith(".xlsx"):
                raise ValueError("Bitte eine XLSX-Datei auswählen.")
            data = file.read(2 * 1024 * 1024 + 1)
            lines = imports.read_workbook(data)
            entries, missing, marker = imports.preview(db, project_id, source_key, lines)
            token = save_preview(dict(project_id=project_id, source_key=source_key, checksum=sha256(data).hexdigest(),
                                      lines=lines, marker=marker))
            return render_template("preview.html", title="Importvorschau", project=one(db, "project", project_id),
                                   token=token, source_key=source_key, entries=entries, missing=missing,
                                   choices=imports.STATUSES, people=repo.employees(db))
        except ValueError as error:
            flash(str(error), "error")
    return render_template("import.html", title="Excel-Import", projects=repo.projects(db)), (
        400 if request.method == "POST" else 200
    )


def previews_dir():
    directory = Path(current_app.config["DATABASE"]).parent / "import-previews"
    directory.mkdir(mode=0o700, exist_ok=True)
    return directory


def save_preview(data):
    directory = previews_dir()
    for old in directory.glob("*.json"):
        try:
            if time() - old.stat().st_mtime > 1800:
                old.unlink(missing_ok=True)
        except FileNotFoundError:
            pass
    token = secrets.token_hex(24)
    file = directory / f"{token}.json"
    with file.open("x", encoding="utf-8") as descriptor:
        json.dump(dict(data, owner=session["csrf_token"]), descriptor)
    return token


@bp.post("/import/uebernehmen")
def confirm_import():
    db = get_db()
    token = request.form.get("token", "")
    if not re.fullmatch(r"[a-f0-9]{48}", token):
        abort(400, description="Bitte zuerst eine Importvorschau erstellen.")
    file = previews_dir() / f"{token}.json"
    preview_data = None
    try:
        with transaction(db):
            if time() - file.stat().st_mtime > 1800:
                raise ValueError("Die Vorschau ist abgelaufen. Bitte die Datei erneut prüfen.")
            preview_data = json.loads(file.read_text(encoding="utf-8"))
            if preview_data.pop("owner") != session["csrf_token"]:
                preview_data = None
                raise ValueError("Bitte eine eigene Importvorschau erstellen.")
            if not db.execute("SELECT 1 FROM project WHERE id = ?", (preview_data["project_id"],)).fetchone():
                raise ValueError("Der Auftrag ist nicht mehr verfügbar.")
            count = imports.apply(db, **preview_data, form=request.form)
            # Remove the ticket before releasing the write lock so a retry cannot reapply decisions.
            file.unlink()
        flash(f"Import abgeschlossen. Geänderte oder neue Aufgaben: {count}.")
        return redirect(url_for("web.tasks_view", project=preview_data["project_id"]))
    except (ValueError, FileNotFoundError) as error:
        message = str(error) if isinstance(error, ValueError) else "Die Vorschau ist abgelaufen oder wurde bereits übernommen."
        if preview_data:
            project_id = preview_data["project_id"]
            entries, missing, marker = imports.preview(db, project_id, preview_data["source_key"], preview_data["lines"])
            if marker == preview_data["marker"]:
                flash(message, "error")
                return render_template("preview.html", title="Importvorschau", project=one(db, "project", project_id),
                                       token=token, source_key=preview_data["source_key"], entries=entries,
                                       missing=missing, choices=imports.STATUSES, people=repo.employees(db)), 400
        abort(400, description=message)


REGIONS = {
    "": "Deutschlandweit", "BW": "Baden-Württemberg", "BY": "Bayern", "BE": "Berlin",
    "BB": "Brandenburg", "HB": "Bremen", "HH": "Hamburg", "HE": "Hessen",
    "MV": "Mecklenburg-Vorpommern", "NI": "Niedersachsen", "NW": "Nordrhein-Westfalen",
    "RP": "Rheinland-Pfalz", "SL": "Saarland", "SN": "Sachsen", "ST": "Sachsen-Anhalt",
    "SH": "Schleswig-Holstein", "TH": "Thüringen",
}


@bp.post("/arbeitszeitmodelle/<int:key>/region")
def work_region(key):
    db = get_db()
    one(db, "work_model", key)
    try:
        region = edits.choose(request.form.get("region"), REGIONS)
        with transaction(db):
            result = db.execute("UPDATE work_model SET region = ? WHERE id = ? AND region = ?",
                                (region, key, request.form.get("previous_region")))
            if result.rowcount != 1:
                raise ValueError("Die Feiertagsregion wurde inzwischen geändert. Bitte neu laden.")
        flash("Feiertagsregion gespeichert.")
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("web.month", month=request.form.get("month"), _anchor="feiertagsregion"))

