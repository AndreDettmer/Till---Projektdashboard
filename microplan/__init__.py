from pathlib import Path
import secrets

import click
from flask import Flask, abort, request, session

from . import demo, timeutil
from .db import close_db, get_db, migrate, transaction


def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE=str(Path(app.instance_path) / "microplan.sqlite"),
        MAX_CONTENT_LENGTH=3 * 1024 * 1024,
        MAX_FORM_PARTS=20000,
        MAX_FORM_MEMORY_SIZE=2 * 1024 * 1024,
        DEMO_AUTO_SEED=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if config:
        app.config.update(config)
    Path(app.instance_path).mkdir(exist_ok=True, parents=True)
    from .views import bp

    app.register_blueprint(bp)
    app.teardown_appcontext(close_db)
    app.jinja_env.filters.update(de_date=timeutil.day_string, de_time=timeutil.moment_string, hours=timeutil.hours,
                                 hour_form=timeutil.hour_form)
    with app.app_context():
        db = get_db()
        migrate(db)
        if app.config["DEMO_AUTO_SEED"]:
            demo.seed(db)
        if app.secret_key is None:
            with transaction(db):
                db.execute("INSERT INTO setting VALUES ('session_secret', ?) ON CONFLICT(name) DO NOTHING",
                           (secrets.token_hex(32),))
                app.secret_key = db.execute("SELECT value FROM setting WHERE name = 'session_secret'").fetchone()[0]

    @app.before_request
    def verify_form():
        if request.method == "POST":
            supplied = request.form.get("csrf_token", "")
            if not session.get("csrf_token") or not secrets.compare_digest(
                    session["csrf_token"].encode(), supplied.encode()):
                abort(400, description="Formularschutz ungültig. Bitte die Seite erneut öffnen.")

    @app.context_processor
    def common():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(32)
        return {"csrf_token": session["csrf_token"]}

    @app.cli.command("demo-reset")
    @click.option("--yes", is_flag=True, help="Alle lokalen Demodaten ausdrücklich ersetzen.")
    def demo_reset(yes):
        if not yes:
            click.confirm("Lokale Demodaten einschließlich aller Änderungen zurücksetzen?", abort=True)
        demo.seed(get_db(), reset=True)
        click.echo("Synthetische Demodaten wurden neu angelegt.")

    return app
