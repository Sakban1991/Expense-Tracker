# Spec: Registration

## Overview

Implement user registration for Spendly. The registration page (`templates/register.html`) already renders a name/email/password form that POSTs to `/register`, but `app.py` only handles GET — submitted data is currently rejected. This step adds POST handling to the `/register` route: server-side validation, duplicate-email detection, password hashing with werkzeug, and insertion into the existing `users` table. Registration is the second step of the Spendly roadmap — it builds directly on the Step 1 database layer and is required before login/logout (Step 3) and profile (Step 4).

## Depends on

- Step 1 — Database setup (`database/db.py` with `get_db()`, `init_db()`, `users` table) — complete.

## Routes

- `GET /register` — render registration form — public
- `POST /register` — validate input, create user account — public

## Database changes

None. The `users` table from Step 1 (`id`, `name`, `email` UNIQUE, `password_hash`, `created_at`) already supports registration. Do not alter the schema.

## Templates

- **Create:** none
- **Modify:**
    - `templates/register.html` — form gains a required "Confirm password" field (`name="confirm_password"`, type password) below the password field; email field repopulates on validation failure via `value="{{ email or '' }}"`.
    - `templates/base.html` — optional: after successful registration the navbar "Sign in / Get started" links may need a logged-in state, but full navbar state belongs to Step 3 (login/logout). Leave navbar unchanged in this step.

## Files to change

- `app.py` — add POST handler for `/register`, import `request`, `redirect`, `url_for`, `generate_password_hash`

## Files to create

- None

## New dependencies

None. `werkzeug` is already in `requirements.txt`.

## Rules for implementation

- No SQLAlchemy or ORMs — raw `sqlite3` via `database.db.get_db()` only
- Parameterised queries only — never build SQL with string formatting or f-strings
- Passwords hashed with `werkzeug.security.generate_password_hash` — never stored in plaintext
- Use CSS variables — never hardcode hex values in templates or CSS
- All templates extend `base.html`
- Validate on the server even though the form has HTML5 `required` attributes
- Validation rules:
    - name: required, non-empty after trimming
    - email: required, basic format check, stored lowercase
    - password: required, minimum 8 characters
    - confirm_password: required, must match password exactly (error: "Passwords do not match.")
- On duplicate email: re-render the form with a friendly error ("An account with this email already exists") — do not leak whether an email exists beyond this message
- On success: redirect to `/login` (login is Step 3; do not auto-login)
- Always close DB connections (use the try/finally pattern from `db.py`)
- Keep route grouping comment style used in `app.py`

## Definition of done

- [ ] Submitting the form with valid name, email, and password creates a row in `users` with a hashed password (verify with a DB query — hash must not equal the plaintext)
- [ ] Email is stored lowercase regardless of input case
- [ ] Submitting a duplicate email re-renders the form with an error message, and no second row is created
- [ ] Submitting an empty name, a password shorter than 8 characters, or mismatched password/confirm-password re-renders the form with an error and inserts nothing
- [ ] Successful registration redirects to `/login`
- [ ] `GET /register` still renders the blank form
- [ ] App starts without errors and existing pages (landing, login, terms, privacy) are unaffected
- [ ] `pytest` passes
