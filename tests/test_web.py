import re

from microplan import create_app
from microplan.db import get_db
from microplan.timeutil import DAY

from conftest import post


def test_start_persistence_and_explicit_reset(app, client, anchor):
    start = f"{anchor}T10:00"
    end = f"{anchor}T11:00"
    result = post(client, "/einsaetze/neu", {"employee_id": 1, "project_id": 2, "kind": "consulting",
                  "status": "confirmed", "location": "remote", "starts": start, "ends": end,
                  "title": "Planung gespeichert"})
    assert result.status_code == 302
    assert post(client, "/projekte/1/restschaetzung", {"hours": "40", "comment": "Neue Schätzung"}).status_code == 302
    restarted = create_app(dict(app.config, DEMO_AUTO_SEED=True))
    with restarted.app_context():
        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM schema_version").fetchone()[0] == 1
        assert db.execute("SELECT title FROM assignment WHERE title = 'Planung gespeichert'").fetchone()
        assert db.execute("SELECT minutes FROM estimate WHERE project_id = 1").fetchone()[0] == 2400
    assert "Demo-Modus" in client.get("/").text
    assert restarted.test_cli_runner().invoke(args=["demo-reset"], input="n\n").exit_code != 0
    with restarted.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM estimate").fetchone()[0] == 1
    assert restarted.test_cli_runner().invoke(args=["demo-reset", "--yes"]).exit_code == 0
    with restarted.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM estimate").fetchone()[0] == 0
        assert get_db().execute("SELECT COUNT(*) FROM employee").fetchone()[0] == 5


def test_edit_validation_conflicts_and_version(client, anchor):
    route = "/einsaetze/1"
    values = {"employee_id": 1, "project_id": 1, "kind": "customer", "status": "confirmed",
              "location": "onsite", "starts": f"{anchor}T10:00", "ends": f"{anchor}T11:00",
              "title": "Termin verschoben", "version": "1"}
    assert post(client, route, dict(values, ends=values["starts"])).status_code == 400
    assert client.post(route, data=values).status_code == 400
    assert post(client, route, values).status_code == 302
    assert "inzwischen geändert" in post(client, route, values).text
    assert "Überschneidung: Urlaub / Termin verschoben" in client.get(f"/tag?day={anchor}&employee=1").text


def test_day_week_month_filters_and_project_span(client, anchor):
    end = anchor + 6 * DAY
    overview = client.get(f"/?start={anchor}&end={end}&team=1&employee=1")
    assert overview.status_code == 200 and "Mara Feld" in overview.text
    assert "Verf.</span><b>28 h" in overview.text
    assert "Bel.</span><b>26 h" in overview.text
    assert "Frei</span><b>2 h" in overview.text
    assert overview.text.count('class="heat-cell') == 1
    assert "Unbekannt" in client.get(f"/?start={anchor}&end={end}&team=2").text
    assert "Keine Mitarbeiter" in client.get(f"/?start={anchor}&end={end}&team=2&employee=1").text
    assert "Zeitraum muss" in client.get(f"/?start={end}&end={anchor}").text
    assert client.get("/").text.count('class="heat-cell') == 40
    week = client.get(f"/woche?start={anchor}&end={end}&employee=1").text
    assert "Auftragsbeiträge" in week and "EO-2601/01 · Kundentermin · 8 h" in week
    day = client.get(f"/tag?day={anchor+DAY}&employee=1").text
    assert "Abwesenheit &amp; Sperren" in day and "Outlook-Demo verknüpft" in day
    month = str(anchor)[:7]
    body = client.get(f"/monat?month={month}&employee=1").text
    assert "Freie Beratungstage" in body
    start = anchor.replace(day=1)
    next_month = (start.replace(day=28) + 4 * DAY).replace(day=1)
    weekdays = sum((start + n * DAY).weekday() < 5 for n in range((next_month - start).days))
    assert f"<td>{weekdays * 8} h</td>" in body
    assert post(client, f"/monat?team=1&employee=1", {"month": month, "consulting_day": "7,5"}).status_code == 302
    assert 'value="7,5"' in client.get(f"/monat?month={month}&employee=1").text
    limited = client.get(f"/projekte?start={anchor}&end={anchor}").text
    assert "Davon außerhalb des gewählten Zeitraums</dt><dd>16 h" in limited


def test_calendar_explicit_assignment_and_issues(app, client, anchor, monkeypatch):
    monkeypatch.setattr("microplan.views.today", lambda: anchor)
    issues = client.get("/klaerung").text
    assert "Reisezeit ungeklärt" in issues and "Auftrag fehlt" in issues and "Kapazität an 56 Tagen unbekannt" in issues
    assert "Letzter gültiger Datenstand" in issues and "HRworks-Demo" in issues
    assert post(client, "/kalender/3", {"version": "1", "project_id": "3"}).status_code == 302
    assert post(client, "/kalender/3", {"version": "1", "project_id": "2"}).status_code == 400
    with app.app_context():
        assert get_db().execute("SELECT project_id FROM calendar_event WHERE id = 3").fetchone()[0] == 3
    assert "Einsatz verknüpft" in client.get("/kalender").text


def test_all_main_views_and_download(client):
    for location in ("/", "/woche", "/tag", "/projekte", "/aufgaben", "/monat", "/klaerung", "/kalender", "/import"):
        response = client.get(location)
        assert response.status_code == 200 and 'lang="de"' in response.text
    download = client.get("/import/beispiel.xlsx")
    assert download.status_code == 200 and download.data.startswith(b"PK")


def test_regional_holiday_configuration_and_invalid_task_date(app, client):
    month = "/monat?month=01.2027&employee=1"
    before = client.get(month)
    assert 'value="01.2027"' in before.text and "Feiertagsregion je Arbeitszeitmodell" in before.text
    result = post(client, "/arbeitszeitmodelle/1/region", {"month": "2027-01", "region": "BW", "previous_region": "NI"})
    assert result.status_code == 302
    assert 'value="BW" selected' in client.get(month).text
    response = post(client, "/aufgaben/1", {
        "version": "1", "title": "Frist bearbeiten", "status": "Offen", "due": "31.02.2027",
    })
    assert response.status_code == 400
    assert "Ungültige Fälligkeit" in response.text and 'value="31.02.2027"' in response.text


def test_minute_values_round_trip():
    from microplan.timeutil import hour_form, hour_input

    for minutes in (0, 1, 7, 60, 67, 453, 480):
        assert hour_input(hour_form(minutes)) == minutes
