# Spec: Profile Page Design

## Overview

Implement the profile page for Spendly — the first logged-in-only page in the roadmap. This step builds on the authentication flow from Steps 1–3 (registration, login, logout) and introduces a `login_required` guard that will be reused for all subsequent protected routes. The profile page displays the signed-in user's account information (name, email, account creation date) and serves as the anchor for future account-management features (password change, email update, data export). It reuses the `.auth-section` / `.auth-card` layout pattern from registration and login for visual consistency, but read-only and styled as a "card" rather than a form.

## Depends on

- Step 1 — Database setup (`database/db.py` with `get_db()`, `users` table with `created_at`) — complete.
- Step 2 — Registration (creates users with `created_at`) — complete.
- Step 3 — Login and Logout (session handling, navbar logged-in state, `GET /logout` implemented) — complete.

## Routes

- `GET /profile` — render user profile page — **logged-in only** (redirects to `/login` if no session)

No other new routes. The existing placeholder `GET /profile` in `app.py` is replaced.

## Database changes

**No database changes.** The `users` table from Step 1 already contains all required fields: `id`, `name`, `email`, `password_hash`, `created_at`. The profile page is read-only — no writes.

## Templates

- **Create:** `templates/profile.html` — new template extending `base.html`, using the `.auth-section` / `.auth-card` pattern to display user info in a read-only card layout.
- **Modify:** none (base.html already has the logged-in navbar state from Step 3).

## Files to change

- `app.py` — add `login_required` helper (or inline guard) and implement real `GET /profile` route that fetches the current user and renders `profile.html`; remove the placeholder `return "Profile page — coming in Step 4"`.

## Files to create

- `templates/profile.html` — new template for the profile page.
- `tests/test_profile.py` — tests for the profile route (access control, content rendering, logged-in redirect behavior), following patterns from `tests/test_login_logout.py` and `tests/test_registration.py`.

## New dependencies

No new dependencies. Uses only Flask, sqlite3, and werkzeug (already in requirements.txt).

## Rules for implementation

- No SQLAlchemy or ORMs — raw `sqlite3` via `database.db.get_db()` only
- Parameterised queries only — never build SQL with string formatting or f-strings
- Passwords never displayed or logged — profile is read-only display of `name`, `email`, `created_at`
- Use CSS variables — never hardcode hex values in templates or CSS
- All templates extend `base.html`
- Implement a reusable `login_required` pattern (inline guard in this step; can be refactored to a decorator in a later step)
- On `/profile` without a valid session: redirect to `/login` (not 401/403) — consistent with `/login` and `/register` redirect behavior
- Fetch the user by `session["user_id"]` (already set on login) — do not re-query by email
- Close DB connections with try/finally pattern from `db.py`
- Keep route grouping comment style used in `app.py`
- The profile card should match the visual style of `.auth-card` but use semantic read-only elements (e.g., `<dl>` with `<dt>`/`<dd>` or simple `<p>` rows) — no `<form>`, no `<input>`
- `created_at` should be displayed in a human-friendly format (e.g., "January 15, 2025") — use Python's `datetime` for formatting or Jinja filter
- No client-side JS changes needed — `static/js/main.js` untouched

## Definition of done

- [ ] Visiting `GET /profile` without being logged in redirects to `/login`
- [ ] Visiting `GET /profile` while logged in returns HTTP 200
- [ ] The page displays a user info card with a name and email
- [ ] The page displays at least three summary stat values (e.g. total spent, transaction count, top category)
- [ ] The page displays a transaction history table with at least three hardcoded rows
- [ ] The page displays a category breakdown section with at least three categories
- [ ] The navbar shows the logged-in state (username + logout link)
- [ ] No hex colour values appear in profile.html — only CSS variables
- [ ] The profile page uses the `.auth-section` / `.auth-card` layout (centered card, consistent spacing/typography with auth pages)
- [ ] `created_at` is displayed in a readable format (e.g., "January 15, 2025" or "Jan 15, 2025")
- [ ] No form elements on the profile page — purely informational read-only display
- [ ] The `/profile` placeholder string ("Profile page — coming in Step 4") is removed from `app.py`
- [ ] App starts without errors and existing pages (landing, register, login, terms, privacy, logout) are unaffected
- [ ] `pytest` passes, including the new `tests/test_profile.py`