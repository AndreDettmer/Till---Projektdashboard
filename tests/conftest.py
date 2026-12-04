from datetime import date

import pytest

from microplan import create_app, demo
from microplan.db import get_db
from microplan.timeutil import DAY, today


@pytest.fixture
def anchor():
    # A future Monday in a week free of holidays in Niedersachsen.
    year = today().year + 1
    june = date(year, 6, 14)
    return june - june.weekday() * DAY


@pytest.fixture
def app(tmp_path, anchor):
    config = {"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite"),
              "SECRET_KEY": "test-key", "DEMO_AUTO_SEED": False}
    app = create_app(config)
    with app.app_context():
        demo.seed(get_db(), anchor=anchor)
    return app


@pytest.fixture
def client(app):
    return app.test_client()


def post(client, route, data, **kwargs):
    if not client.get_cookie("session"):
        client.get("/")
    with client.session_transaction() as session:
        token = session["csrf_token"]
    return client.post(route, data={**data, "csrf_token": token}, **kwargs)
