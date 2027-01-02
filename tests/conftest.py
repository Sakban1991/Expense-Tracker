import sys
from pathlib import Path

import pytest

# Ensure the project root is importable regardless of how pytest is invoked
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture()
def app(tmp_path, monkeypatch):
    """Flask app configured against a throwaway SQLite database in tmp_path."""
    import database.db as db_module
    from app import app as flask_app

    test_db = tmp_path / "test_spendly.db"
    monkeypatch.setattr(db_module, "DB_PATH", test_db)
    db_module.init_db()

    flask_app.config["TESTING"] = True
    yield flask_app


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def db_conn(app):
    """Connection to the test database for asserting on rows."""
    import database.db as db_module

    conn = db_module.get_db()
    yield conn
    conn.close()
