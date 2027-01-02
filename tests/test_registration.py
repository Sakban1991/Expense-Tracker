from werkzeug.security import check_password_hash


VALID_PAYLOAD = {
    "name": "Test User",
    "email": "test.user@example.com",
    "password": "password123",
    "confirm_password": "password123",
}


def test_get_register_renders_form(client):
    response = client.get("/register")
    assert response.status_code == 200
    assert b"Create your account" in response.data
    assert b"<form" in response.data


def test_valid_registration_creates_user(client, db_conn):
    response = client.post("/register", data=VALID_PAYLOAD)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")

    row = db_conn.execute(
        "SELECT name, email, password_hash FROM users WHERE email = ?",
        (VALID_PAYLOAD["email"],),
    ).fetchone()
    assert row is not None
    assert row["name"] == "Test User"
    assert row["password_hash"] != VALID_PAYLOAD["password"]
    assert check_password_hash(row["password_hash"], VALID_PAYLOAD["password"])


def test_email_stored_lowercase(client, db_conn):
    payload = {**VALID_PAYLOAD, "email": "Mixed@Case.COM"}
    client.post("/register", data=payload)

    row = db_conn.execute(
        "SELECT email FROM users WHERE email = ?", ("mixed@case.com",)
    ).fetchone()
    assert row is not None


def test_duplicate_email_renders_error(client, db_conn):
    client.post("/register", data=VALID_PAYLOAD)
    response = client.post("/register", data=VALID_PAYLOAD)

    assert response.status_code == 200
    assert b"already exists" in response.data

    count = db_conn.execute(
        "SELECT COUNT(*) FROM users WHERE email = ?", (VALID_PAYLOAD["email"],)
    ).fetchone()[0]
    assert count == 1


def test_short_password_renders_error(client, db_conn):
    payload = {**VALID_PAYLOAD, "password": "short", "confirm_password": "short"}
    response = client.post("/register", data=payload)

    assert response.status_code == 200
    assert b"at least 8 characters" in response.data

    count = db_conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    assert count == 0


def test_password_mismatch_renders_error(client, db_conn):
    payload = {**VALID_PAYLOAD, "confirm_password": "different123"}
    response = client.post("/register", data=payload)

    assert response.status_code == 200
    assert b"Passwords do not match" in response.data

    count = db_conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    assert count == 0


def test_empty_name_renders_error(client, db_conn):
    payload = {**VALID_PAYLOAD, "name": "   "}
    response = client.post("/register", data=payload)

    assert response.status_code == 200
    assert b"enter your full name" in response.data

    count = db_conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    assert count == 0


def test_invalid_email_renders_error(client, db_conn):
    payload = {**VALID_PAYLOAD, "email": "not-an-email"}
    response = client.post("/register", data=payload)

    assert response.status_code == 200
    assert b"valid email" in response.data

    count = db_conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    assert count == 0


def test_failed_submission_repopulates_name_and_email(client):
    payload = {**VALID_PAYLOAD, "password": "short", "confirm_password": "short"}
    response = client.post("/register", data=payload)

    assert response.status_code == 200
    assert b'value="Test User"' in response.data
    assert b'value="test.user@example.com"' in response.data
