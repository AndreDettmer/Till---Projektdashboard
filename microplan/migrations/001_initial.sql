CREATE TABLE team (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE employee (
    id INTEGER PRIMARY KEY,
    team_id INTEGER NOT NULL REFERENCES team(id),
    name TEXT NOT NULL
);
CREATE TABLE work_model (
    id INTEGER PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES employee(id),
    valid_from TEXT NOT NULL,
    valid_until TEXT,
    region TEXT NOT NULL DEFAULT 'NI',
    UNIQUE (employee_id, valid_from),
    CHECK (valid_until IS NULL OR valid_until >= valid_from)
);
CREATE TABLE work_day (
    model_id INTEGER NOT NULL REFERENCES work_model(id),
    weekday INTEGER NOT NULL CHECK (weekday BETWEEN 0 AND 6),
    start_minute INTEGER NOT NULL CHECK (start_minute BETWEEN 0 AND 1439),
    minutes INTEGER NOT NULL CHECK (minutes >= 0),
    PRIMARY KEY (model_id, weekday),
    CHECK (start_minute + minutes <= 1440)
);
CREATE TABLE customer (
    id INTEGER PRIMARY KEY,
    external_key TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL
);
CREATE TABLE project (
    id INTEGER PRIMARY KEY,
    eo_key TEXT NOT NULL UNIQUE,
    customer_id INTEGER NOT NULL REFERENCES customer(id),
    title TEXT NOT NULL,
    starts TEXT NOT NULL,
    ends TEXT NOT NULL,
    budget INTEGER NOT NULL CHECK (budget >= 0),
    status TEXT NOT NULL DEFAULT 'Aktiv'
);
CREATE TABLE project_employee (
    project_id INTEGER NOT NULL REFERENCES project(id),
    employee_id INTEGER NOT NULL REFERENCES employee(id),
    role TEXT NOT NULL,
    PRIMARY KEY (project_id, employee_id, role)
);
CREATE TABLE actual (
    id INTEGER PRIMARY KEY,
    source_key TEXT NOT NULL UNIQUE,
    project_id INTEGER NOT NULL REFERENCES project(id),
    employee_id INTEGER NOT NULL REFERENCES employee(id),
    day TEXT NOT NULL,
    minutes INTEGER NOT NULL CHECK (minutes >= 0),
    kind TEXT NOT NULL CHECK (kind IN ('consulting', 'travel', 'other'))
);
CREATE TABLE estimate (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES project(id),
    minutes INTEGER NOT NULL CHECK (minutes >= 0),
    recorded_at TEXT NOT NULL,
    comment TEXT NOT NULL DEFAULT '',
    author TEXT NOT NULL DEFAULT 'Demo'
);
CREATE TABLE task (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES project(id),
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    due TEXT,
    status TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    external_people TEXT NOT NULL DEFAULT '',
    source TEXT NOT NULL DEFAULT 'Manuell',
    version INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE task_employee (
    task_id INTEGER NOT NULL REFERENCES task(id) ON DELETE CASCADE,
    employee_id INTEGER NOT NULL REFERENCES employee(id),
    PRIMARY KEY (task_id, employee_id)
);
CREATE TABLE assignment (
    id INTEGER PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES employee(id),
    project_id INTEGER REFERENCES project(id),
    task_id INTEGER REFERENCES task(id),
    travel_for INTEGER REFERENCES assignment(id),
    title TEXT NOT NULL,
    starts TEXT NOT NULL,
    ends TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('consulting', 'customer', 'travel', 'block')),
    status TEXT NOT NULL CHECK (status IN ('confirmed', 'tentative', 'cancelled', 'declined')),
    location TEXT NOT NULL CHECK (location IN ('remote', 'onsite', 'unknown')),
    version INTEGER NOT NULL DEFAULT 1,
    CHECK (ends > starts)
);
CREATE TABLE calendar_event (
    id INTEGER PRIMARY KEY,
    calendar_key TEXT NOT NULL,
    instance_key TEXT NOT NULL,
    project_id INTEGER REFERENCES project(id),
    title TEXT NOT NULL,
    starts TEXT NOT NULL,
    ends TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('confirmed', 'tentative', 'cancelled', 'declined')),
    location TEXT NOT NULL CHECK (location IN ('remote', 'onsite', 'unknown')),
    external_people TEXT NOT NULL DEFAULT '',
    source_as_of TEXT NOT NULL,
    version INTEGER NOT NULL DEFAULT 1,
    UNIQUE (calendar_key, instance_key),
    CHECK (ends > starts)
);
CREATE TABLE calendar_person (
    event_id INTEGER NOT NULL REFERENCES calendar_event(id),
    employee_id INTEGER NOT NULL REFERENCES employee(id),
    assignment_id INTEGER UNIQUE REFERENCES assignment(id),
    PRIMARY KEY (event_id, employee_id)
);
CREATE TABLE calendar_travel (
    event_id INTEGER NOT NULL,
    employee_id INTEGER NOT NULL,
    assignment_id INTEGER NOT NULL UNIQUE REFERENCES assignment(id),
    FOREIGN KEY (event_id, employee_id) REFERENCES calendar_person(event_id, employee_id),
    PRIMARY KEY (event_id, employee_id, assignment_id)
);
CREATE TABLE absence (
    id INTEGER PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES employee(id),
    source TEXT NOT NULL,
    source_key TEXT NOT NULL,
    title TEXT NOT NULL,
    starts TEXT NOT NULL,
    ends TEXT NOT NULL,
    UNIQUE (source, source_key),
    CHECK (ends > starts)
);
CREATE TABLE source_state (
    name TEXT PRIMARY KEY,
    last_good TEXT NOT NULL,
    last_attempt TEXT NOT NULL,
    error TEXT
);
CREATE TABLE setting (
    name TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE import_run (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES project(id),
    source_key TEXT NOT NULL,
    checksum TEXT NOT NULL,
    applied_at TEXT NOT NULL
);
CREATE TABLE import_mapping (
    project_id INTEGER NOT NULL REFERENCES project(id),
    source_key TEXT NOT NULL,
    task_id INTEGER NOT NULL UNIQUE REFERENCES task(id),
    external_id TEXT,
    row_number INTEGER NOT NULL,
    source_json TEXT NOT NULL,
    applied_json TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (project_id, source_key, task_id),
    UNIQUE (project_id, source_key, external_id)
);
CREATE TABLE import_position (
    id INTEGER PRIMARY KEY,
    run_id INTEGER NOT NULL REFERENCES import_run(id),
    row_number INTEGER NOT NULL,
    task_id INTEGER REFERENCES task(id),
    decision TEXT NOT NULL,
    message TEXT
);
CREATE INDEX assignment_period ON assignment(starts, ends);
CREATE INDEX calendar_period ON calendar_event(starts, ends);
CREATE INDEX absence_period ON absence(starts, ends);
