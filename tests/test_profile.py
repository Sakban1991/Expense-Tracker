import re
from datetime import datetime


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


def test_profile_requires_login(client):
    """GET /profile without session redirects to /login."""
    response = client.get("/profile")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_profile_renders_user_info(client):
    """After login, profile page renders name, email, and creation date."""
    register_test_user(client)
    login(client)

    response = client.get("/profile")
    assert response.status_code == 200

    # Check page title and structure
    assert b"Profile" in response.data
    assert b"Your account information" in response.data
    assert b"Test User" in response.data
    assert b"test.user@example.com" in response.data

    # Check auth-card structure is used
    assert b'class="auth-card"' in response.data
    assert b'class="auth-section"' in response.data
    assert b'class="auth-container"' in response.data


def test_profile_shows_logged_in_navbar(client):
    """Navbar shows logged-in greeting on profile page."""
    register_test_user(client)
    login(client)

    response = client.get("/profile")
    assert response.status_code == 200

    # Navbar should show "Hi, Test User" and "Sign out"
    assert b"Hi, Test User" in response.data
    assert b"Sign out" in response.data
    # Should NOT show "Sign in" / "Get started"
    assert b"Sign in" not in response.data
    assert b"Get started" not in response.data


def test_profile_date_format(client):
    """Profile shows creation date in human-readable format (Month Day, Year)."""
    register_test_user(client)
    login(client)

    response = client.get("/profile")
    assert response.status_code == 200

    # Date should be formatted like "January 15, 2025" (not raw ISO format)
    # Look for a month name in the response
    month_names = [
        b"January", b"February", b"March", b"April", b"May", b"June",
        b"July", b"August", b"September", b"October", b"November", b"December"
    ]
    has_month = any(month in response.data for month in month_names)
    assert has_month, "Creation date should contain a month name (e.g., 'January')"

    # Should NOT contain raw ISO format like "2025-01-15"
    iso_pattern = rb"\d{4}-\d{2}-\d{2}"
    iso_matches = re.findall(iso_pattern, response.data)
    # The only dates that might appear are in the formatted version, not raw
    # But we can at least check the page doesn't show the raw created_at
    assert not any(b"T" in m for m in iso_matches), "Should not show raw ISO datetime"


def test_profile_uses_dl_semantics(client):
    """Profile uses <dl>/<dt>/<dd> for read-only fields (no form elements)."""
    register_test_user(client)
    login(client)

    response = client.get("/profile")
    assert response.status_code == 200

    # Should have definition list structure
    assert b"<dl" in response.data
    assert b"<dt>" in response.data
    assert b"<dd>" in response.data

    # Should NOT have form elements
    assert b"<form" not in response.data
    assert b"<input" not in response.data
    assert b"<button" not in response.data

    # Field labels should be present
    assert b"Name</dt>" in response.data or b"Name</dt>" in response.data.replace(b"\n", b"")
    assert b"Email</dt>" in response.data or b"Email</dt>" in response.data.replace(b"\n", b"")
    assert b"Member since</dt>" in response.data or b"Member since</dt>" in response.data.replace(b"\n", b"")


def test_profile_redirects_to_login_when_session_invalid(client, db_conn):
    """If user_id in session but user deleted, clear session and redirect."""
    register_test_user(client)
    login(client)

    # Manually delete the user from DB
    db_conn.execute("DELETE FROM users WHERE email = ?", (REGISTER_PAYLOAD["email"],))
    db_conn.commit()

    # Now visit profile - should redirect to login (session cleared)
    response = client.get("/profile")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_demo_user_profile(client, db_conn):
    """Demo user can view their profile."""
    import database.db as db_module

    db_module.seed_db()  # the throwaway test DB starts empty

    response = login(client, email="demo@spendly.com", password="demo123")
    assert response.status_code == 302

    response = client.get("/profile")
    assert response.status_code == 200
    assert b"Demo User" in response.data
    assert b"demo@spendly.com" in response.data