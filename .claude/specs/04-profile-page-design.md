# Spec: Profile Page Design

## Overview

Implement the profile page for Spendly — the first logged-in-only page in the roadmap. This step builds on the authentication flow from Steps 1–3 (registration, login, logout) and introduces a `login_required` guard that will be reused for all subsequent protected routes. The profile page displays the signed-in user's account information (name, email, account creation date), summary statistics, recent transaction history, and a category breakdown with progress bars (mirroring the landing page mock dashboard style). It reuses the `.auth-section` / `.auth-card` layout pattern from registration and login for visual consistency, and introduces a dashboard-style two-column grid for the transaction table and category progress bars.

## Depends on

- Step 1 — Database setup (`database/db.py` with `get_db()`, `users` table with `created_at`) — complete.
- Step 2 — Registration (creates users with `created_at`) — complete.
- Step 3 — Login and Logout (session handling, navbar logged-in state, `GET /logout` implemented) — complete.

## Routes

- `GET /profile` — render user profile page — **logged-in only** (redirects to `/login` if no session)

No other new routes. The existing placeholder `GET /profile` in `app.py` is replaced.

## Database changes

**No database changes.** The `users` table from Step 1 already contains all required fields: `id`, `name`, `email`, `password_hash`, `created_at`. The `expenses` table provides transaction data for summary stats, recent transactions, and category breakdown. The profile page is read-only — no writes.

## Templates

- **Create:** `templates/profile.html` — new template extending `base.html`:
  - User info card using `.auth-section` / `.auth-card` pattern
  - 4 summary stat cards with Lucide icons
  - Dashboard grid (`.dashboard-grid`) with two panels side by side:
    - Left: Recent transactions table (`.tx-table`) with category badges
    - Right: Category breakdown with progress bars (`.category-bars`) using landing-page-style `.mock-bar-track` / `.mock-bar` pattern
- **Modify:** `templates/base.html` — add Lucide CDN script for icons

## Files to change

- `app.py` — add `login_required` inline guard to `/profile` route; fetch user, summary stats (total spent, transaction count, largest expense, top category), recent transactions (5), category breakdown from DB; format `created_at`; render `profile.html` with `fmt` helper
- `static/css/style.css` — add styles for `.profile-section`, `.stats-grid`, `.stat-card`, `.tx-table`, `.category-badge`, `.dashboard-grid`, `.dashboard-panel`, `.category-bars`, `.category-bar-row`, `.category-bar-track`, `.category-bar-fill`, category-specific colors, hover states
- `templates/base.html` — add Lucide CDN script

## Backend / Database Integration

The profile page uses **server-side rendering** — no separate API layer. The route handler in `app.py` directly queries SQLite via `database.db.get_db()`:

```python
# 1. Auth guard
if "user_id" not in session:
    return redirect(url_for("login"))

# 2. Single DB connection (try/finally)
conn = get_db()
try:
    # 3. User lookup by session ID
    user = conn.execute(
        "SELECT id, name, email, created_at FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()

    # 4. Summary stats (aggregation)
    stats = conn.execute(
        "SELECT COALESCE(SUM(amount),0) as total_spent, COUNT(*) as transaction_count, MAX(amount) as largest_expense FROM expenses WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()

    # 5. Top category
    top_category = conn.execute(
        "SELECT category, SUM(amount) as total FROM expenses WHERE user_id = ? GROUP BY category ORDER BY total DESC LIMIT 1",
        (session["user_id"],)
    ).fetchone()

    # 6. Recent transactions (5)
    transactions = conn.execute(
        "SELECT amount, category, date, description FROM expenses WHERE user_id = ? ORDER BY date DESC, id DESC LIMIT 5",
        (session["user_id"],)
    ).fetchall()

    # 7. Category breakdown
    categories = conn.execute(
        "SELECT category, SUM(amount) as total, COUNT(*) as count FROM expenses WHERE user_id = ? GROUP BY category ORDER BY total DESC",
        (session["user_id"],)
    ).fetchall()
finally:
    conn.close()

# 8. Format date, define currency helper, render template
return render_template("profile.html", user=user, stats=stats, transactions=transactions, categories=categories, fmt=fmt)
```

**Key points:**
- No REST API — template receives data directly from route handler
- All queries use parameterized SQL (`?` placeholders)
- Single connection per request (try/finally)
- Session provides `user_id` — no re-query by email
- Currency formatting helper (`fmt`) passed to template for reuse

## Files to create

- `templates/profile.html` — new template for the profile page
- `tests/test_profile.py` — tests for the profile route (access control, content rendering, navbar state, date format, semantic HTML, session hygiene, demo user)

## New dependencies

No new dependencies. Uses only Flask, sqlite3, and werkzeug (already in requirements.txt).

## Rules for implementation

- No SQLAlchemy or ORMs — raw `sqlite3` via `database.db.get_db()` only
- Parameterised queries only — never build SQL with string formatting or f-strings
- Passwords never displayed or logged — profile is read-only display of `name`, `email`, `created_at`
- Use CSS variables — never hardcode hex values in templates or CSS (category bar colors use CSS variables like `--accent`, `--accent-2`, or semantic hex fallbacks in CSS only)
- All templates extend `base.html`
- Implement a reusable `login_required` pattern (inline guard in this step; can be refactored to a decorator in a later step)
- On `/profile` without a valid session: redirect to `/login` (not 401/403) — consistent with `/login` and `/register` redirect behavior
- Fetch the user by `session["user_id"]` (already set on login) — do not re-query by email
- Close DB connections with try/finally pattern from `db.py`
- Keep route grouping comment style used in `app.py`
- The profile card should match the visual style of `.auth-card` but use semantic read-only elements (e.g., `<dl>` with `<dt>`/`<dd>` or simple `<p>` rows) — no `<form>`, no `<input>`
- `created_at` should be displayed in a human-friendly format (e.g., "January 15, 2025") — use Python's `datetime` for formatting or Jinja filter
- Category progress bars calculate percentage of total spend per category, styled like landing page mock bars (`.mock-bar-track` / `.mock-bar`)
- Dashboard grid stacks vertically on mobile (via responsive CSS)
- No client-side JS changes needed — `static/js/main.js` untouched; Lucide icons initialized via inline script in `profile.html`

## Definition of done

- [ ] Visiting `GET /profile` without being logged in redirects to `/login`
- [ ] Visiting `GET /profile` while logged in returns HTTP 200
- [ ] The page displays a user info card with a name and email
- [ ] The page displays at least four summary stat values (total spent, transaction count, largest expense, top category)
- [ ] The page displays a transaction history table with at least three rows (date, category badge, description, amount)
- [ ] The page displays a category breakdown section with progress bars (at least three categories)
- [ ] Category progress bars show percentage of total spend with colored fills (like landing page mock bars)
- [ ] Transaction table and category breakdown display side by side on desktop, stacked on mobile
- [ ] The navbar shows the logged-in state (username + logout link)
- [ ] No hex colour values appear in profile.html — only CSS variables
- [ ] The profile page uses the `.auth-section` / `.auth-card` layout (centered card, consistent spacing/typography with auth pages)
- [ ] `created_at` is displayed in a readable format (e.g., "January 15, 2025" or "Jan 15, 2025")
- [ ] No form elements on the profile page — purely informational read-only display
- [ ] The `/profile` placeholder string ("Profile page — coming in Step 4") is removed from `app.py`
- [ ] Login redirects to `/profile` instead of `/landing`
- [ ] App starts without errors and existing pages (landing, register, login, terms, privacy, logout) are unaffected
- [ ] `pytest` passes, including the new `tests/test_profile.py`