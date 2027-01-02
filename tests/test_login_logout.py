import re


REGISTER_PAYLOAD = {
    "name": "Test User",
    "email": "test.user@example.com",
    "password": "password123",
    "confirm_password": "password123",
}


def register_test_user(client):
    """Create a user through the real registration flow."""
    return client.post("/register", data=REGISTER_PAYLOAD)


def login(client, email=REGISTER_PAYLOAD["email"], password=REGISTER_PAYLOAD["password"]):
    return client.post("/login", data={"email": email, "password": password})


def test_login_page_renders_form(client):
    response = client.get("/login")
    assert response.status_code == 200
    assert b"Welcome back" in response.data
    assert b'<input' in response.data
    assert b'name="email"' in response.data
    assert b'name="password"' in response.data


def test_valid_login_sets_session_and_redirects_to_profile(client):
    register_test_user(client)
    response = login(client)

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/profile")

    with client.session_transaction() as session:
        assert session["user_id"] is not None
        assert session["name"] == "Test User"


def test_login_with_demo_credentials(client, db_conn):
    """The seeded demo user must be able to sign in."""
    import database.db as db_module

    db_module.seed_db()  # the throwaway test DB starts empty
    row = db_conn.execute(
        "SELECT id, name FROM users WHERE email = ?", ("demo@spendly.com",)
    ).fetchone()
    assert row is not None

    response = login(client, email="demo@spendly.com", password="demo123")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/profile")

    with client.session_transaction() as session:
        assert session["user_id"] == row["id"]


def test_wrong_password_shows_flash_and_stays_on_login(client):
    register_test_user(client)
    response = login(client, password="wrong-password")

    assert response.status_code == 200
    assert b"Invalid email or password." in response.data
    assert b'value="test.user@example.com"' in response.data

    # Password must never be repopulated
    password_input = re.search(rb'<input[^>]*name="password"[^>]*>', response.data)
    assert password_input is not None
    assert b"value=" not in password_input.group(0)


def test_unknown_email_shows_same_generic_flash(client):
    response = login(client, email="nobody@example.com", password="whatever123")

    assert response.status_code == 200
    assert b"Invalid email or password." in response.data


def test_no_session_after_failed_login(client):
    register_test_user(client)
    login(client, password="wrong-password")

    with client.session_transaction() as session:
        assert "user_id" not in session


def test_logout_redirects_home_and_clears_session(client):
    register_test_user(client)
    login(client)

    response = client.get("/logout")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")

    with client.session_transaction() as session:
        assert "user_id" not in session
        assert "name" not in session


def test_signed_in_user_cannot_access_login_and_register(client):
    register_test_user(client)
    login(client)

    for path in ("/login", "/register"):
        response = client.get(path)
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/")


def test_logout_when_signed_out_is_harmless(client):
    response = client.get("/logout")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")

    with client.session_transaction() as session:
        assert "user_id" not in session


def test_logout_route_is_no_longer_a_stub(client):
    """GET /logout must redirect, not return the raw placeholder text."""
    response = client.get("/logout", follow_redirects=True)
    assert b"Logout" not in response.data or b"<form" in response.data
    assert b"coming in Step 3" not in response.data


def test_registration_flow_still_works(client):
    register_response = register_test_user(client)
    assert register_response.status_code == 302
    assert register_response.headers["Location"].endswith("/login")

    login_response = login(client)
    assert login_response.status_code == 302
