# Spec: Login and Logout

## Overview

Implement login and logout for Spendly. The login page (`templates/login.html`) already renders an email/password form that POSTs to `/login`, but `app.py` only handles GET, and `/logout` is a placeholder returning text. This step adds POST handling to `/login` (credential verification with werkzeug, session setup), implements `/logout` (session teardown), and switches the navbar in `base.html` to a logged-in state. Flask's signed-cookie `session` is the auth mechanism — no Flask-Login, no JWT. This is the third step of the roadmap: it builds on the Step 2 registration (accounts exist in `users`) and is required before the profile page (Step 4), which will be the first logged-in-only page.

## Depends on

- Step 1 — Database setup (`database/db.py` with `get_db()`, `users` table) — complete.
- Step 2 — Registration (users can be created with hashed passwords; `POST /register` redirects to `/login`) — complete.

## Routes

- `GET /login` — render login form — public (always renders the form, even when signed in)
- `POST /login` — verify email + password against `users`, start a session, redirect to `/` — public
- `GET /logout` — clear the session, redirect to `/` — public (replaces the placeholder; harmless when not signed in)

No other routes change. A `login_required` guard is deliberately deferred to Step 4, when the first protected page exists.

## Database changes

None. The `users` table from Step 1 (`id`, `name`, `email` UNIQUE, `password_hash`, `created_at`) already supports login. Do not alter the schema. The seeded demo user (`demo@spendly.com` / `demo123`) must be able to sign in.

## Templates

- **Create:** none
- **Modify:**
    - `templates/base.html` — navbar becomes state-aware: when `session.get("user_id")` is set, show a greeting with the user's name (e.g. `Hi, {{ session.get("name") }}`) and a "Sign out" link to `/logout`; otherwise show the current "Sign in" / "Get started" links. Flask exposes `session` to Jinja automatically, so no context processor is needed.
    - `templates/login.html` — error display uses Flask flash messages (`get_flashed_messages()`) instead of an `error` template variable, rendered into the existing `.auth-error` block; email input repopulates on failed login via `value="{{ email or '' }}"` (mirroring `register.html`).

## Files to change

- `app.py` — add `session`, `flash` and `check_password_hash` imports, set `app.secret_key`, implement `POST /login` (redirect to `/`) and real `GET /logout` (redirect to `/`)
- `templates/base.html` — logged-in navbar state
- `templates/login.html` — flash-message error display; email repopulation on failed login

## Files to create

- `tests/test_login_logout.py` — tests following the pattern in `tests/test_registration.py` (use the existing `client` / `db_conn` fixtures from `tests/conftest.py`; create users via `POST /register`, not raw inserts)

## New dependencies

None. `werkzeug` is already in `requirements.txt`; `session` is part of Flask.

## Rules for implementation

- No SQLAlchemy or ORMs — raw `sqlite3` via `database.db.get_db()` only
- Parameterised queries only — never build SQL with string formatting or f-strings
- Passwords verified with `werkzeug.security.check_password_hash` — never compare hashes directly, never store or log plaintext
- `app.secret_key` is required for sessions — read from the `SECRET_KEY` environment variable with a dev fallback constant (e.g. `os.environ.get("SECRET_KEY", "dev-secret-key-change-me")`); add `import os`
- On successful login: `session.clear()` first (session-fixation hygiene), then store `user_id` and `name`, then redirect to `/`
- On failed login: `flash("Invalid email or password.")` and re-render the form — a single generic message for both wrong password and unregistered email (no account enumeration); repopulate the email but never the password
- Look up the user by lowercase email (registration stores emails lowercase), then verify the hash with `check_password_hash`
- On logout: `session.clear()`, then redirect to `/`; visiting `/logout` while signed out is not an error
- A signed-in visitor hitting `GET /login` or `GET /register` is redirected to `/` (the form pages are signed-out only)
- Always close DB connections (use the try/finally pattern from `db.py`)
- Keep route grouping comment style used in `app.py`
- Use CSS variables — never hardcode hex values; all templates extend `base.html`
- No client-side changes needed — `static/js/main.js` untouched

## Definition of done

- [ ] Visiting `GET /login` renders the login form with email and password fields (for signed-out visitors; a signed-in visitor is redirected to `/`)
- [ ] Submitting the form with valid credentials (e.g. demo@spendly.com / demo123) sets `session["user_id"]` and redirects to `/`
- [ ] Submitting with a wrong password shows "Invalid email or password." flash and stays on the login page
- [ ] Submitting with an unregistered email shows the same generic error flash
- [ ] Visiting `GET /logout` clears the session and redirects to `/`
- [ ] After logout, `session["user_id"]` is no longer present
- [ ] The `/logout` route no longer returns the raw stub string
- [ ] Registration flow is unaffected: `POST /register` still creates users and redirects to `/login`, where the new account can immediately sign in
- [ ] App starts without errors and existing pages (landing, terms, privacy) are unaffected
- [ ] `pytest` passes, including the new `tests/test_login_logout.py`
