"""SQLite connections, migrations and transactions."""
from contextlib import contextmanager
from pathlib import Path
import sqlite3

from flask import current_app, g


def connect(path):
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


@contextmanager
def transaction(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
        db.commit()
    except BaseException:
        db.rollback()
        raise


def migrate(db):
    db.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY)")
    for file in sorted(Path(__file__).with_name("migrations").glob("*.sql")):
        version = int(file.name.split("_", 1)[0])
        with transaction(db):
            if db.execute("SELECT 1 FROM schema_version WHERE version = ?", (version,)).fetchone():
                continue
            statement = ""
            for line in file.read_text(encoding="utf-8").splitlines(keepends=True):
                statement += line
                if sqlite3.complete_statement(statement):
                    db.execute(statement)
                    statement = ""
            if statement.strip():
                raise ValueError(f"Unvollständige Migration {file.name}")
            db.execute("INSERT INTO schema_version VALUES (?)", (version,))
