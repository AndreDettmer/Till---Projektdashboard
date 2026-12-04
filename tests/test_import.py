from io import BytesIO
import re

from openpyxl import Workbook

from microplan import imports, planning, repository as repo
from microplan.db import get_db
from microplan.timeutil import DAY

from conftest import post

HEADER = ["ToDo", "Was wird benötigt? / Was ist zu tun?", "Fälligkeit", "Zuständig",
          "Status", "Notiz / nächster Schritt", "Aufgaben-ID"]


def xlsx(records, header=HEADER):
    book = Workbook()
    sheet = book.active
    sheet.title = "Projektplan"
    sheet["B2"] = "=COUNTA(A11:A30)"
    sheet.append([])
    sheet.cell(10, 1, header[0])
    for column, title in enumerate(header[1:], 2):
        sheet.cell(10, column, title)
    for record in records:
        sheet.append(record)
    book.create_sheet("Status & Hinweise")["A1"] = "Hinweise"
    data = BytesIO()
    book.save(data)
    book.close()
    return data.getvalue()


def line(title, day, status="Offen", key=None):
    return [title, "Beschreibung", day, "Mara Feld; Externe Person", status, "Notiz", key]


def upload(client, *lines, data=None, key="Plan A"):
    file = BytesIO(data if data is not None else xlsx(lines))
    return post(client, "/import", {"project_id": "1", "source_key": key, "workbook": (file, "plan.xlsx")},
                content_type="multipart/form-data")


def token(response):
    match = re.search(r'name="token" value="([a-f0-9]+)"', response.text)
    assert match, response.text
    return match.group(1)


def fields(row, action, status="Offen"):
    return {f"decision_{row}": action, f"status_{row}": status, f"people_{row}": ["1"],
            f"external_{row}": "Externe Person"}


def confirm(client, preview, decisions):
    return post(client, "/import/uebernehmen", {"token": token(preview), **decisions})


def counts(app, anchor):
    with app.app_context():
        db = get_db()
        return (db.execute("SELECT COUNT(*) FROM task").fetchone()[0],
                db.execute("SELECT COUNT(*) FROM import_run").fetchone()[0],
                planning.person_summary(planning.daily_plan(db, repo.employees(db), anchor, anchor + 7 * DAY)[1])["booked"])


def test_preview_only_repeated_and_frists_without_booking(app, client, anchor):
    before = counts(app, anchor)
    lines = [line("Freigabe", anchor + DAY, key="A"), line("Rückmeldung", anchor + 2 * DAY, key="B")]
    preview = upload(client, *lines)
    assert preview.status_code == 200 and "Neue Aufgabe" in preview.text and "Frist" in preview.text
    assert "Externe Person" in preview.text and counts(app, anchor) == before
    assert confirm(client, preview, {**fields(11, "new"), **fields(12, "new")}).status_code == 302
    assert counts(app, anchor) == (before[0] + 2, before[1] + 1, before[2])
    same = upload(client, *lines)
    assert same.text.count("Unverändert lassen") == 2
    assert confirm(client, same, {}).status_code == 302
    assert counts(app, anchor) == (before[0] + 2, before[1] + 2, before[2])
    assert confirm(client, same, {}).status_code == 400
    with app.app_context():
        db = get_db()
        task = db.execute("SELECT * FROM task WHERE title = 'Freigabe'").fetchone()
        assert task["external_people"] == "Externe Person"
        assert db.execute("SELECT employee_id FROM task_employee WHERE task_id = ?", (task["id"],)).fetchone()[0] == 1


def test_changed_due_missing_remains_and_renamed_requires_choice(app, client, anchor):
    first = upload(client, line("Freigabe", anchor), line("Abstimmung", anchor))
    assert confirm(client, first, {**fields(11, "new"), **fields(12, "new")}).status_code == 302
    update = upload(client, line("Freigabe", anchor + 3 * DAY))
    assert "Änderung vorgeschlagen" in update.text and "Abstimmung bleibt erhalten" in update.text
    assert confirm(client, update, fields(11, "apply")).status_code == 302
    with app.app_context():
        db = get_db()
        assert db.execute("SELECT due FROM task WHERE title = 'Freigabe'").fetchone()[0] == str(anchor + 3 * DAY)
        assert db.execute("SELECT id FROM task WHERE title = 'Abstimmung'").fetchone()
    renamed = upload(client, line("Neu benannt", anchor), line("Freigabe", anchor + 3 * DAY))
    assert "Mehrdeutige Zuordnung" in renamed.text and "Zuordnung prüfen" in renamed.text
    assert confirm(client, renamed, {}).status_code == 302
    assert "Entscheidung offen" in client.get("/klaerung").text
    with app.app_context():
        assert not get_db().execute("SELECT id FROM task WHERE title = 'Neu benannt'").fetchone()


def test_manual_changes_require_explicit_overwrite_and_stale_preview_is_rejected(app, client, anchor):
    first = upload(client, line("Freigabe", anchor))
    assert confirm(client, first, fields(11, "new")).status_code == 302
    prior = upload(client, line("Freigabe", anchor + DAY))
    with app.app_context():
        task = get_db().execute("SELECT * FROM task WHERE title = 'Freigabe'").fetchone()
    assert post(client, f"/aufgaben/{task['id']}", {
        "version": task["version"], "title": task["title"], "status": "Blockiert",
        "due": task["due"], "note": "Manueller Stand",
    }).status_code == 302
    assert "Seit der Vorschau gab es Änderungen" in confirm(client, prior, fields(11, "apply")).text
    changed = upload(client, line("Freigabe", anchor + DAY))
    assert "manuell bearbeitet" in changed.text
    assert confirm(client, changed, {}).status_code == 302
    with app.app_context():
        db = get_db()
        row = db.execute("SELECT due, note, status FROM task WHERE id = ?", (task["id"],)).fetchone()
        assert tuple(row) == (str(anchor), "Manueller Stand", "Blockiert")
    approved = upload(client, line("Freigabe", anchor + DAY))
    assert confirm(client, approved, fields(11, "apply")).status_code == 302
    with app.app_context():
        row = get_db().execute("SELECT due, status FROM task WHERE id = ?", (task["id"],)).fetchone()
        assert tuple(row) == (str(anchor + DAY), "Offen")


def test_atomic_import_invalid_rows_status_mapping_and_formulas(app, client, anchor):
    before = counts(app, anchor)
    preview = upload(client, line("Gültige Aufgabe", anchor), line("Ungültiges Datum", "35.13.2026"))
    assert "Ungültige Fälligkeit" in preview.text
    assert confirm(client, preview, {**fields(11, "new"), **fields(12, "new")}).status_code == 400
    assert counts(app, anchor) == before
    assert confirm(client, preview, fields(11, "new")).status_code == 302
    changed = upload(client, line("Unbekannter Status", anchor, "Sonderstatus", key="status"),
                     line("=SUM(1,2)", None), [None] * 7)
    assert "Unbekannter Status" in changed.text and "1 Zeilen" in changed.text
    assert confirm(client, changed, fields(11, "new", "Zur Prüfung")).status_code == 302
    with app.app_context():
        row = get_db().execute("SELECT status FROM task WHERE title = 'Unbekannter Status'").fetchone()
        assert row[0] == "Zur Prüfung"
    assert "Pflichtspalten fehlen" in upload(client, data=xlsx([["Test"]], header=["ToDo"])).text
    assert upload(client, data=b"kein xlsx").status_code == 400
    assert imports.read_workbook(client.get("/import/beispiel.xlsx").data)[0]["external_id"] == "DEMO-01"
