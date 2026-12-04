from datetime import UTC, date, datetime

from microplan import planning, repository as repo
from microplan.db import get_db
from microplan.timeutil import DAY, local, stamp


def calculate(db, anchor):
    return planning.daily_plan(db, repo.employees(db), anchor, anchor + 7 * DAY)


def test_reference_capacity_and_double_counting(app, anchor):
    with app.app_context():
        db = get_db()
        days = calculate(db, anchor)[1]
        totals = planning.person_summary(days)
        assert [totals[key] for key in ("target", "blocked", "available", "booked", "free")] == [
            2400, 720, 1680, 1560, 120,
        ]
        assert days[0]["blocked"] == 480  # Two source records for one absence.
        assert sum(d["booked_by"].get(("EO-2601/01", "customer"), 0)
                   + d["booked_by"].get(("EO-2601/01", "consulting"), 0) for d in days) == 960
        assert days[4]["booked_by"] == {("EO-2601/01", "travel"): 120}
        assert db.execute("SELECT due FROM task WHERE id = 1").fetchone()[0] == (anchor + 4 * DAY).isoformat()
        assert db.execute("SELECT SUM(minutes) FROM actual").fetchone()[0] == 810
        assert [e["id"] for e in days[1]["details"] if e["event_id"] == 1] == [1]


def test_budgets_estimates_overrun_and_period(app, anchor):
    with app.app_context():
        db = get_db()
        as_of = local(anchor).astimezone(UTC)
        def project():
            return planning.project_budgets(db, as_of, anchor + 2 * DAY, anchor + 4 * DAY)[0]

        before = project()
        assert [before[k] for k in ("actual", "travel_actual", "budget_rest", "planned", "unplanned", "outside")] == [
            720, 90, 3240, 960, 2280, 480,
        ]
        db.execute("INSERT INTO estimate (project_id, minutes, recorded_at) VALUES (1, 2400, ?)", (stamp(as_of),))
        after = project()
        assert after["unplanned"] == 1440
        assert after["budget_rest"] == 3240
        db.execute("UPDATE estimate SET minutes = 300")
        assert project()["excess"] == 660
        db.execute("DELETE FROM estimate")
        db.execute("UPDATE actual SET minutes = 4200 WHERE kind = 'consulting'")
        overflow = project()
        assert overflow["budget_rest"] == -240 and overflow["needs_estimate"]
        db.execute("UPDATE assignment SET status = 'cancelled' WHERE id = 1")
        assert project()["planned"] == 480


def test_part_time_team_totals_no_netted_overplanning(app, anchor):
    with app.app_context():
        db = get_db()
        plans = calculate(db, anchor)
        jonas = planning.person_summary(plans[2])
        assert (jonas["target"], plans[2][4]["target"]) == (1440, 0)
        # 30 h available / 32 h booked and 10 h free on another team member.
        db.execute("UPDATE assignment SET status = 'cancelled' WHERE id = 10")
        db.execute("DELETE FROM calendar_person WHERE employee_id IN (3, 5)")
        for key, person, offset, start, end in [(20, 3, 0, 540, 1020), (21, 3, 1, 540, 1020),
                                                (22, 3, 2, 540, 1020), (23, 3, 3, 540, 1020),
                                                (24, 5, 0, 540, 1020), (25, 5, 1, 540, 1020),
                                                (26, 5, 2, 540, 1020), (27, 5, 3, 540, 900)]:
            db.execute("""
                INSERT INTO assignment (id, employee_id, project_id, title, starts, ends, kind, status, location)
                VALUES (?, ?, 2, 'Test', ?, ?, 'consulting', 'confirmed', 'remote')
            """, (key, person, stamp(local(anchor + offset * DAY, start)), stamp(local(anchor + offset * DAY, end))))
        plans = calculate(db, anchor)
        total = planning.team_summary([planning.person_summary(plans[p]) for p in (3, 5)])
        assert (total["free"], total["over"]) == (600, 120)


def model(day, minutes=480):
    return [{"id": 1, "weekday": day.weekday(), "valid_from": "2021-01-01", "valid_until": None,
             "start_minute": 540, "minutes": minutes, "region": "NI"}]


def entry(day, start, end, kind, status="confirmed", name=None):
    return {"begin": local(day, start).astimezone(UTC), "end": local(day, end).astimezone(UTC),
            "kind": kind, "status": status, "title": name or kind}


def test_overlapping_blocks_duplicated_partial_absence_and_clipping(anchor):
    spans = [entry(anchor, 540, 720, "block"), entry(anchor, 660, 840, "block")]
    assert planning.daily_capacity(anchor, model(anchor), spans)["blocked"] == 300
    duplicate = [entry(anchor, 540, 780, "absence"), entry(anchor, 540, 780, "absence")]
    assert planning.daily_capacity(anchor, model(anchor), duplicate)["blocked"] == 240
    earlier = entry(anchor, 420, 660, "absence")
    assert planning.daily_capacity(anchor, model(anchor), [earlier])["blocked"] == 120


def test_unavailable_unknown_and_travel_outside(anchor):
    visit = entry(anchor, 540, 660, "customer")
    zero = planning.person_summary([planning.daily_capacity(anchor, model(anchor, 0), [visit])])
    unknown = planning.person_summary([planning.daily_capacity(anchor, [], [visit])])
    assert (zero["available"], zero["over"], zero["percent"]) == (0, 120, None)
    assert (unknown["available"], unknown["free"], unknown["booked"]) == (None, None, 120)
    travel = entry(anchor, 480, 600, "travel")
    work = planning.daily_capacity(anchor, model(anchor), [travel, visit])
    assert (work["booked"], work["outside_travel"], work["conflicts"]) == (180, 60, [("travel", "customer")])
    incomplete = planning.daily_capacity(anchor, [], [travel])
    assert incomplete["unknown_travel"] == 120


def test_unassigned_multiplayer_external_status_and_stale(app, anchor):
    with app.app_context():
        db = get_db()
        days = calculate(db, anchor)
        for person in (3, 5):
            item = next(e for e in days[person][1]["details"] if e["event_id"] == 3)
            assert item["booked"] == 120 and item["project_id"] is None and not item["has_travel"]
        assert sum(e["event_id"] == 3 for person in days.values() for day in person for e in day["details"]
                   if e["kind"] == "customer") == 2
        assert days[3][2]["tentative"] == 90 and days[3][2]["booked"] == 0
        db.execute("UPDATE calendar_event SET status = 'declined' WHERE id = 3")
        assert calculate(db, anchor)[3][1]["booked"] == 0
        db.execute("UPDATE calendar_event SET status = 'cancelled' WHERE id = 3")
        assert calculate(db, anchor)[5][1]["booked"] == 0
        db.execute("UPDATE calendar_event SET status = 'confirmed' WHERE id = 3")
        last_good = next(s["last_good"] for s in repo.sources(db) if s["name"] == "Outlook-Demo")
        repo.note_source(db, "Outlook-Demo", stamp(local(anchor)), "Ausfall")
        source = next(s for s in repo.sources(db) if s["name"] == "Outlook-Demo")
        assert source["last_good"] == last_good and source["error"] == "Ausfall"
        assert calculate(db, anchor)[3][1]["booked"] == 120


def test_regional_holidays_and_local_time():
    day = date(2026, 1, 6)  # Epiphany in BW, regular weekday in NI.
    ni = model(day)
    bw = [dict(ni[0], region="BW")]
    assert planning.daily_capacity(day, ni, [])["available"] == 480
    assert planning.daily_capacity(day, bw, [])["available"] == 0
    assert planning.daily_capacity(day, bw, [])["holiday"]
