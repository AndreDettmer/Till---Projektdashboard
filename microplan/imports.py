"""Read-only workbook parsing and explicit, transactional import reconciliation."""
from collections import Counter
from datetime import date, datetime
from hashlib import sha256
from io import BytesIO
import json
from zipfile import BadZipFile, ZipFile

from defusedxml.common import DefusedXmlException
from openpyxl import Workbook, load_workbook
from openpyxl.utils.exceptions import InvalidFileException
from xml.etree.ElementTree import ParseError

from . import repository as repo
from .timeutil import DAY, now, stamp, today

STATUSES = ("Offen", "In Bearbeitung", "Wartet auf Rückmeldung", "Zur Prüfung", "Blockiert", "Erledigt", "Entfällt")
HEADERS = {
    "todo": "title", "was wird benötigt? / was ist zu tun?": "description",
    "was wird benötigt?": "description", "was ist zu tun?": "description",
    "fälligkeit": "due", "zuständig": "people", "status": "status",
    "notiz / nächster schritt": "note", "aufgaben-id": "external_id",
}
FIELDS = ("title", "description", "due", "status", "note", "external_people")


def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return sha256(dump(value).encode()).hexdigest()


def read_date(value):
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    for pattern in ("%d.%m.%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(str(value).strip(), pattern).date().isoformat()
        except ValueError:
            pass
    raise ValueError("Ungültige Fälligkeit. Erwartet wird ein Excel-Datum oder TT.MM.JJJJ.")


def read_workbook(data):
    if len(data) > 2 * 1024 * 1024:
        raise ValueError("Die XLSX-Datei darf höchstens 2 MB groß sein.")
    try:
        with ZipFile(BytesIO(data)) as archive:
            parts = archive.infolist()
            if len(parts) > 200 or sum(part.file_size for part in parts) > 12 * 1024 * 1024:
                raise ValueError("Die entpackte Arbeitsmappe überschreitet das Größenlimit.")
            if any(part.filename.lower().endswith("vbaproject.bin") for part in parts):
                raise ValueError("Dateien mit Makros werden nicht verarbeitet.")
        book = load_workbook(BytesIO(data), read_only=True, data_only=False, keep_links=False)
        try:
            if "Projektplan" not in book.sheetnames:
                raise ValueError("Das Tabellenblatt „Projektplan“ fehlt.")
            sheet = book["Projektplan"]
            sheet.reset_dimensions()
            return parse_sheet(sheet)
        finally:
            book.close()
    except (BadZipFile, InvalidFileException, DefusedXmlException, ParseError,
            KeyError, OSError, TypeError, IndexError) as error:
        raise ValueError("Die Datei ist keine lesbare XLSX-Arbeitsmappe.") from error


def parse_sheet(sheet):
    headers = None
    result = []
    for number, cells in enumerate(sheet.iter_rows(max_col=64), 1):
        if number > 1500:
            raise ValueError("Der Projektplan darf höchstens 1.500 Zeilen enthalten.")
        values = [cell.value for cell in cells]
        if headers is None:
            candidate = {HEADERS.get(str(value).strip().lower()): i for i, value in enumerate(values)}
            if "title" in candidate:
                if not set(HEADERS.values()) - {"external_id"} <= candidate.keys():
                    raise ValueError("Pflichtspalten fehlen. Verwende die Spalten aus dem Beispielplan.")
                headers = {key: i for key, i in candidate.items() if key is not None}
            continue

        relevant = {key: values[i] for key, i in headers.items()}
        title = relevant["title"]
        if isinstance(title, str) and title.strip() and cells[headers["title"]].data_type == "f":
            continue
        if not isinstance(title, str) or not title.strip():
            if any(relevant[key] for key in ("description", "due", "people", "status", "note", "external_id")
                   if key in relevant and cells[headers[key]].data_type != "f"):
                result.append({"row": number, "title": "(ohne ToDo)", "errors": ["ToDo fehlt."]})
            continue
        errors = []
        if any(cells[i].data_type == "f" for key, i in headers.items() if key != "title"):
            errors.append("Formeln in Aufgabenfeldern sind nicht zulässig.")
        if any(len(str(value)) > 2000 for value in relevant.values() if value is not None):
            errors.append("Ein Feld überschreitet die Grenze von 2.000 Zeichen.")
        try:
            due = read_date(relevant["due"])
        except ValueError as error:
            due = None
            errors.append(str(error))
        status = str(relevant["status"] or "Offen").strip()
        if status not in STATUSES:
            errors.append(f"Unbekannter Status „{status}“. Bitte einen Status zuordnen.")
        payload = {
            key: str(relevant.get(key) if relevant.get(key) is not None else "").strip()[:2000]
            for key in ("title", "description", "people", "note", "external_id")
        }
        result.append(dict(payload, row=number, due=due, status=status, errors=errors))
    if headers is None:
        raise ValueError("Die Überschriften im Blatt „Projektplan“ wurden nicht gefunden.")
    if not result:
        raise ValueError("Der Projektplan enthält keine Aufgabenzeilen.")
    id_counts = Counter(line.get("external_id") for line in result if line.get("external_id"))
    for line in result:
        if id_counts[line.get("external_id")] > 1:
            line["errors"].append("Aufgaben-ID kommt mehrfach vor.")
    return result


def demo_workbook():
    book = Workbook()
    sheet = book.active
    sheet.title = "Projektplan"
    sheet["A1"] = "Synthetischer Projektplan · microPLAN"
    sheet.append([])
    sheet.append(["ToDo", "Was wird benötigt? / Was ist zu tun?", "Fälligkeit", "Zuständig",
                  "Status", "Notiz / nächster Schritt", "Aufgaben-ID"])
    sheet.append(["Freigabe vorbereiten", "Freigabeunterlagen zusammenstellen", today() + 10 * DAY,
                  "Mara Feld; Externes Projektbüro", "Offen", "Mit dem Kundenteam abstimmen", "DEMO-01"])
    sheet.append(["Ergebnisse dokumentieren", "Protokoll der Projektbesprechung", today() + 15 * DAY,
                  "Jonas Berg", "In Bearbeitung", "", "DEMO-02"])
    book.create_sheet("Status & Hinweise")["A1"] = "Nur synthetische Beispieldaten"
    output = BytesIO()
    book.save(output)
    book.close()
    output.seek(0)
    return output


def task_state(db, task):
    people = [row[0] for row in db.execute(
        "SELECT employee_id FROM task_employee WHERE task_id = ? ORDER BY employee_id", (task["id"],)
    )]
    return {**{field: task[field] for field in FIELDS}, "people_ids": people}


def source_state(line):
    return {key: line[key] for key in ("title", "description", "due", "people", "status", "note")}


def preview(db, project_id, source_key, lines):
    mappings = repo.rows(db, """
        SELECT m.*, t.title FROM import_mapping m JOIN task t ON t.id = m.task_id
        WHERE m.project_id = ? AND m.source_key = ? ORDER BY m.task_id
    """, (project_id, source_key))
    eligible = [line for line in lines if "description" in line]
    states = {m["task_id"]: json.loads(m["source_json"]) for m in mappings}
    by_id = {m["external_id"]: m for m in mappings if m["external_id"]}
    matches = {}
    claimed = set()
    for line in eligible:
        if line["external_id"] in by_id:
            match = by_id[line["external_id"]]
            matches[line["row"]] = match
            claimed.add(match["task_id"])
    incoming = Counter(digest(source_state(line)) for line in eligible if not line["external_id"])
    for line in eligible:
        if line["external_id"]:
            continue
        options = [m for m in mappings if not m["external_id"] and m["task_id"] not in claimed
                   and states[m["task_id"]] == source_state(line)]
        same_row = [m for m in options if m["row_number"] == line["row"]]
        match = same_row[0] if len(same_row) == 1 else (
            options[0] if len(options) == 1 and incoming[digest(source_state(line))] == 1 else None
        )
        if match:
            matches[line["row"]] = match
            claimed.add(match["task_id"])
    for line in eligible:
        if line["row"] in matches or line["external_id"]:
            continue
        options = [m for m in mappings if m["task_id"] not in claimed and not m["external_id"]
                   and states[m["task_id"]]["title"].casefold() == line["title"].casefold()]
        same_title_count = sum(other["title"].casefold() == line["title"].casefold()
                               for other in eligible if other["row"] not in matches)
        if len(options) == 1 and same_title_count == 1:
            matches[line["row"]] = options[0]
            claimed.add(options[0]["task_id"])
    missing = [m for m in mappings if m["task_id"] not in claimed and m["active"]]
    tasks = {task["id"]: task for task in repo.rows(db, "SELECT * FROM task WHERE project_id = ?", (project_id,))}
    people = repo.employees(db)
    comparisons = []
    for line in lines:
        match = matches.get(line["row"])
        entry = dict(line, match=match, choices=[], previous=None)
        comparisons.append(entry)
        if "description" not in line:
            entry.update(action="invalid", people_ids=[], external_people="")
            continue
        names = [name.strip() for name in line["people"].replace("\n", ";").split(";") if name.strip()]
        entry["people_ids"] = sorted({p["id"] for name in names for p in people if p["name"].casefold() == name.casefold()})
        entry["external_people"] = "; ".join(name for name in names if all(p["name"].casefold() != name.casefold() for p in people))
        if match:
            previous = states[match["task_id"]]
            current = task_state(db, tasks[match["task_id"]])
            entry["previous"] = previous
            entry["manual"] = current != json.loads(match["applied_json"])
            unchanged = previous == source_state(line)
            moved = not line["external_id"] and match["row_number"] != line["row"]
            entry["action"] = "review" if moved or (entry["manual"] and not unchanged) else (
                "same" if unchanged else "update"
            )
        elif not line["external_id"] and (missing or incoming[digest(source_state(line))] > 1):
            entry.update(action="ambiguous", choices=[m for m in missing if not m["external_id"]])
        else:
            entry["action"] = "new"
    generation = db.execute("SELECT value FROM setting WHERE name = 'demo_generation'").fetchone()
    marker = digest({"maps": mappings, "versions": sorted((t["id"], t["version"]) for t in tasks.values()),
                     "generation": generation[0] if generation else None})
    return comparisons, missing, marker


def write_task(db, project_id, task_id, fields, people_ids, source):
    if task_id is None:
        cursor = db.execute("""
            INSERT INTO task (project_id, title, description, due, status, note, external_people, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (project_id, *(fields[key] for key in FIELDS), source))
        task_id = cursor.lastrowid
    else:
        db.execute("""
            UPDATE task SET title = ?, description = ?, due = ?, status = ?, note = ?, external_people = ?,
            version = version + 1 WHERE id = ?
        """, (*(fields[key] for key in FIELDS), task_id))
    db.execute("DELETE FROM task_employee WHERE task_id = ?", (task_id,))
    db.executemany("INSERT INTO task_employee VALUES (?, ?)", [(task_id, person) for person in people_ids])
    return task_id


def apply(db, project_id, source_key, checksum, lines, marker, form):
    entries, missing, current_marker = preview(db, project_id, source_key, lines)
    if current_marker != marker:
        raise ValueError("Seit der Vorschau gab es Änderungen. Bitte die Datei erneut prüfen.")
    run = db.execute("""
        INSERT INTO import_run (project_id, source_key, checksum, applied_at) VALUES (?, ?, ?, ?)
    """, (project_id, source_key, checksum, stamp(now()))).lastrowid
    used = set()
    retained = set()
    valid_people = {p["id"] for p in repo.employees(db)}
    count = 0

    def position(row, task_id, decision, message=None):
        db.execute("""
            INSERT INTO import_position (run_id, row_number, task_id, decision, message) VALUES (?, ?, ?, ?, ?)
        """, (run, row, task_id, decision, message))

    for entry in entries:
        number, action, match = entry["row"], entry["action"], entry["match"]
        choice = form.get(f"decision_{number}", "skip")
        task_id = match["task_id"] if match else None
        if choice == "skip":
            if action == "same" and not entry["errors"]:
                position(number, task_id, "unchanged")
            else:
                position(number, task_id, "skipped", f"{entry['title']}: Entscheidung offen")
            continue
        allowed = {"new"} if action == "new" else {"apply"} if match else set()
        if action == "ambiguous":
            allowed = {"new"} | {str(option["task_id"]) for option in entry["choices"]}
        if choice not in allowed:
            raise ValueError(f"Unzulässige Zuordnung in Zeile {number}.")
        if action == "ambiguous" and choice != "new":
            task_id = int(choice)
        if task_id in used:
            raise ValueError("Eine bestehende Aufgabe darf nur einer Importzeile zugeordnet werden.")
        status = form.get(f"status_{number}", entry.get("status", ""))
        fatal = [message for message in entry["errors"] if not message.startswith("Unbekannter Status")]
        if fatal or status not in STATUSES:
            raise ValueError(f"Zeile {number} ist ungültig. Bitte korrigieren oder überspringen.")
        try:
            person_ids = sorted({int(value) for value in form.getlist(f"people_{number}")})
        except ValueError:
            raise ValueError("Ungültige Mitarbeiterzuordnung.") from None
        if not set(person_ids) <= valid_people:
            raise ValueError("Ungültige Mitarbeiterzuordnung.")
        fields = {key: entry[key] for key in ("title", "description", "due", "note")}
        fields.update(status=status, external_people=form.get(f"external_{number}", "").strip())
        if len(fields["external_people"]) > 2000:
            raise ValueError("Die Liste externer Beteiligter ist zu lang.")
        current = dict(fields, people_ids=person_ids)
        if task_id is None or task_state(db, db.execute("SELECT * FROM task WHERE id = ?", (task_id,)).fetchone()) != current:
            task_id = write_task(db, project_id, task_id, fields, person_ids, f"Excel · {source_key}")
            count += 1
        used.add(task_id)
        retained.add(task_id)
        db.execute("""
            INSERT INTO import_mapping (project_id, source_key, task_id, external_id, row_number,
                                        source_json, applied_json) VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(project_id, source_key, task_id) DO UPDATE SET
                row_number = excluded.row_number, source_json = excluded.source_json,
                applied_json = excluded.applied_json, active = 1
        """, (project_id, source_key, task_id, entry["external_id"] or None, number,
              dump(source_state(entry)), dump(current)))
        position(number, task_id, "applied")
    for item in missing:
        if item["task_id"] not in retained:
            position(item["row_number"], item["task_id"], "missing", f"{item['title']}: in der Datei nicht gefunden")
    return count
