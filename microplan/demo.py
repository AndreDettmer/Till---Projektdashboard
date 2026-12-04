"""Synthetic source fixtures. The initial week is relative to the first setup."""
from uuid import uuid4

from . import repository as repo
from .db import transaction
from .timeutil import DAY, local, now, stamp, today


def seed(db, *, reset=False, anchor=None):
    with transaction(db):
        if db.execute("SELECT 1 FROM setting WHERE name = 'demo_seeded'").fetchone() and not reset:
            return
        if reset:
            db.execute("UPDATE assignment SET travel_for = NULL")
            for table in (
                "import_position", "import_mapping", "import_run", "calendar_travel", "calendar_person",
                "calendar_event", "assignment", "task_employee", "task", "estimate", "actual",
                "project_employee", "project", "customer", "absence", "work_day", "work_model",
                "employee", "team", "source_state",
            ):
                db.execute(f"DELETE FROM {table}")
        if reset:
            db.execute("DELETE FROM setting WHERE name != 'session_secret'")
        monday = anchor or (today() + (7 - today().weekday()) * DAY)
        date_text = lambda offset: (monday + offset * DAY).isoformat()
        instant = lambda offset, minute: stamp(local(monday + offset * DAY, minute))
        db.executemany("INSERT INTO team VALUES (?, ?)", [(1, "Beratung"), (2, "Integration")])
        db.executemany("INSERT INTO employee VALUES (?, ?, ?)", [
            (1, 1, "Mara Feld"), (2, 1, "Jonas Berg"), (3, 2, "Lea Winter"),
            (4, 2, "Nils Sommer"), (5, 1, "Eva Roth"),
        ])
        for person, lengths in [(1, [480] * 5), (2, [360] * 4 + [0]), (3, [360] * 5), (5, [480] * 5)]:
            db.execute("INSERT INTO work_model VALUES (?, ?, ?, NULL, 'NI')", (person, person, date_text(-365)))
            db.executemany("INSERT INTO work_day VALUES (?, ?, 540, ?)",
                           [(person, weekday, length) for weekday, length in enumerate(lengths + [0, 0])])
        db.executemany("INSERT INTO customer VALUES (?, ?, ?)", [
            (1, "DEMO-NORD", "Nordstern Werk"), (2, "DEMO-HAFEN", "Hafenblick"),
            (3, "DEMO-LICHT", "Lichtbogen"),
        ])
        db.executemany("INSERT INTO project (id, eo_key, customer_id, title, starts, ends, budget) VALUES (?, ?, ?, ?, ?, ?, ?)", [
            (1, "EO-2601/01", 1, "Digitaler Rechnungseingang", date_text(-10), date_text(48), 3960),
            (2, "EO-2602/01", 2, "Einführung Projektcontrolling", date_text(0), date_text(40), 3360),
            (3, "EO-2603/01", 3, "Prozessaufnahme", date_text(0), date_text(70), 2400),
        ])
        db.executemany("INSERT INTO project_employee VALUES (?, ?, ?)", [(1, 1, "Projektleitung"), (2, 2, "Projektleitung"), (3, 3, "Beratung")])
        db.executemany("INSERT INTO actual VALUES (?, ?, ?, ?, ?, ?, ?)", [
            (1, "EO-DEMO-1", 1, 1, date_text(-18), 720, "consulting"),
            (2, "EO-DEMO-2", 1, 1, date_text(-18), 90, "travel"),
        ])
        db.executemany("INSERT INTO absence VALUES (?, ?, ?, ?, ?, ?, ?)", [
            (1, 1, "HRworks-Demo", "urlaub-1", "Urlaub", instant(0, 540), instant(0, 1020)),
            (2, 1, "Outlook-Demo", "urlaub-1-kalender", "Urlaub", instant(0, 540), instant(0, 1020)),
        ])
        assignments = [
            (1, 1, 1, 1, 540, 1020, "customer", "Workshop Nordstern", "onsite", "confirmed", None),
            (2, 1, 1, 2, 540, 1020, "consulting", "Prozessgestaltung", "remote", "confirmed", None),
            (3, 1, 2, 3, 540, 1020, "consulting", "Projektcontrolling", "remote", "confirmed", None),
            (4, 1, None, 4, 780, 1020, "block", "Interne Teamsperre", "remote", "confirmed", None),
            (5, 1, 1, 4, 540, 660, "travel", "Rückreise Nordstern", "unknown", "confirmed", 1),
            (6, 2, 2, 0, 540, 960, "consulting", "Planungsworkshop", "remote", "confirmed", None),
            (7, 2, 2, 1, 540, 960, "consulting", "Sollkonzept", "remote", "confirmed", None),
            (8, 2, 2, 2, 540, 960, "consulting", "Datenmodellierung", "remote", "confirmed", None),
            (9, 2, 2, 3, 540, 900, "consulting", "Konfiguration", "remote", "confirmed", None),
            (10, 3, 3, 9, 540, 720, "consulting", "Prozessinterviews", "remote", "confirmed", None),
            (11, 5, 3, 3, 600, 720, "consulting", "Reserve für Rückfragen", "remote", "tentative", None),
        ]
        for key, person, project, offset, start, end, kind, title, location, status, link in assignments:
            db.execute("""
                INSERT INTO assignment (id, employee_id, project_id, starts, ends, kind, title, location, status, travel_for)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (key, person, project, instant(offset, start), instant(offset, end), kind, title, location, status, link))
        current = stamp(now())
        db.executemany("""
            INSERT INTO calendar_event (id, calendar_key, instance_key, project_id, title, starts, ends,
                status, location, external_people, source_as_of) VALUES (?, 'demo', ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (1, "workshop-01", 1, "Workshop Nordstern", instant(1, 540), instant(1, 1020), "confirmed", "onsite", "Kundenteam Nordstern", current),
            (2, "workshop-02", 1, "Prozessgestaltung", instant(2, 540), instant(2, 1020), "confirmed", "remote", "", current),
            (3, "workshop-03", None, "Kundentermin vor Ort", instant(1, 630), instant(1, 750), "confirmed", "onsite", "Externes Projektbüro", current),
            (4, "workshop-04", 3, "Abstimmung Prozessaufnahme", instant(2, 660), instant(2, 750), "tentative", "remote", "", current),
        ])
        db.executemany("INSERT INTO calendar_person VALUES (?, ?, ?)", [(1, 1, 1), (2, 1, 2), (3, 3, None), (3, 5, None), (4, 3, None)])
        db.executemany("""
            INSERT INTO task (id, project_id, title, due, status, source) VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (1, 1, "Workshop-Ergebnisse freigeben", date_text(4), "Zur Prüfung", "Excel-Demo"),
            (2, 2, "Kennzahlen abstimmen", date_text(8), "In Bearbeitung", "Manuell"),
            (3, 3, "Prozessinventar finalisieren", date_text(15), "Offen", "Manuell"),
        ])
        db.executemany("INSERT INTO task_employee VALUES (?, ?)", [(1, 1), (2, 2), (3, 3)])
        for source in ("DATEV-EO-Demo", "Outlook-Demo", "HRworks-Demo"):
            repo.note_source(db, source, current)
        repo.note_source(db, "HRworks-Demo", current, "Demo-Lesefehler. Letzter gültiger Datenstand bleibt sichtbar.")
        db.executemany("INSERT INTO setting VALUES (?, ?)", [
            ("demo_seeded", monday.isoformat()), ("demo_generation", uuid4().hex), ("consulting_day", "480"),
        ])
