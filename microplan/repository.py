"""Read models and canonical calendar mapping for the planning service."""
from .timeutil import local, stamp


def rows(db, sql, args=()):
    return [dict(row) for row in db.execute(sql, args)]


def employees(db):
    return rows(db, """
        SELECT e.*, t.name AS team FROM employee e JOIN team t ON t.id = e.team_id
        ORDER BY t.name, e.name
    """)


def projects(db):
    return rows(db, """
        SELECT p.*, c.name AS customer FROM project p JOIN customer c ON c.id = p.customer_id
        ORDER BY p.eo_key
    """)


def events(db):
    return rows(db, "SELECT * FROM calendar_event ORDER BY starts, id")


def time_data(db, start=None, end=None):
    """Return one planning entry per internal participant and canonical event."""
    def window(alias):
        if start is None:
            return "", ()
        return (
            f" AND {alias}.ends > ? AND {alias}.starts < ?",
            (stamp(local(start)), stamp(local(end))),
        )

    where, args = window("a")
    assignments = rows(db, """
        SELECT a.*, 'Einsatz' AS origin, cp.event_id, p.eo_key,
               CASE WHEN EXISTS (
                 SELECT 1 FROM assignment r
                 WHERE r.travel_for = a.id AND r.kind = 'travel' AND r.status = 'confirmed'
               ) OR EXISTS (
                 SELECT 1 FROM calendar_travel ct JOIN assignment r ON r.id = ct.assignment_id
                 WHERE ct.event_id = cp.event_id AND ct.employee_id = a.employee_id
                       AND r.status = 'confirmed'
               ) THEN 1 ELSE 0 END AS has_travel
        FROM assignment a LEFT JOIN project p ON p.id = a.project_id
        LEFT JOIN calendar_person cp ON cp.assignment_id = a.id
        WHERE 1 = 1
    """ + where, args)
    where, args = window("ev")
    calendar = rows(db, """
        SELECT ev.id, cp.employee_id, ev.project_id, ev.title, ev.starts, ev.ends,
               'customer' AS kind, ev.status, ev.location, ev.version, p.eo_key,
               'Outlook-Demo' AS origin, ev.id AS event_id,
               CASE WHEN EXISTS (
                 SELECT 1 FROM calendar_travel ct JOIN assignment r ON r.id = ct.assignment_id
                 WHERE ct.event_id = ev.id AND ct.employee_id = cp.employee_id
                       AND r.status = 'confirmed'
               ) THEN 1 ELSE 0 END AS has_travel
        FROM calendar_event ev JOIN calendar_person cp ON cp.event_id = ev.id
        LEFT JOIN project p ON p.id = ev.project_id
        WHERE cp.assignment_id IS NULL
    """ + where, args)
    where, args = window("a")
    absences = rows(db, """
        SELECT a.*, 'absence' AS kind, 'confirmed' AS status, a.source AS origin
        FROM absence a WHERE 1 = 1
    """ + where, args)
    return sorted(assignments + calendar + absences, key=lambda entry: (entry["starts"], entry["id"]))


def work_models(db, start, end):
    return rows(db, """
        SELECT m.*, d.weekday, d.start_minute, d.minutes
        FROM work_model m LEFT JOIN work_day d ON d.model_id = m.id
        WHERE m.valid_from < ? AND (m.valid_until IS NULL OR m.valid_until >= ?)
        ORDER BY m.valid_from DESC
    """, (end.isoformat(), start.isoformat()))


def sources(db):
    return rows(db, "SELECT * FROM source_state ORDER BY name")


def note_source(db, name, attempted_at, error=None):
    """Failed reads retain the last active data and last successful timestamp."""
    db.execute("""
        INSERT INTO source_state (name, last_good, last_attempt, error) VALUES (?, ?, ?, ?)
        ON CONFLICT(name) DO UPDATE SET last_attempt = excluded.last_attempt, error = excluded.error,
        last_good = CASE WHEN excluded.error IS NULL THEN excluded.last_good ELSE source_state.last_good END
    """, (name, attempted_at if error is None else "", attempted_at, error))
