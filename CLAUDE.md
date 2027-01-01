# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Spendly is a personal expense tracking web application built with Flask. It uses Jinja2 templates for server-side rendering, vanilla JavaScript for client-side interactions, and follows a clean, minimal design system.

## Architecture

### Directory Structure

```
expense-tracker/
├── app.py                 # Flask application entry point with routes
├── requirements.txt       # Python dependencies
├── .gitignore
├── database/
│   ├── __init__.py
│   └── db.py             # Database layer (placeholder - to be implemented)
├── static/
│   ├── css/
│   │   └── style.css     # Complete design system with CSS variables
│   └── js/
│       └── main.js       # Vanilla JS for video modal
└── templates/
    ├── base.html         # Base layout with navbar, main, footer
    ├── landing.html      # Public landing page with hero, features, CTA
    ├── register.html     # Registration form (auth-section + auth-card)
    ├── login.html        # Login form (auth-section + auth-card)
    ├── terms.html        # Terms and Conditions page
    └── privacy.html      # Privacy Policy page
```

### Key Technologies

- **Flask 3.1.3** - Web framework
- **Jinja2** - Template engine (via Flask)
- **SQLite** - Database (via `database/db.py` - to be implemented)
- **CSS Variables** - Design tokens in `:root` (colors, typography, spacing, radii)
- **Vanilla JavaScript** - No framework; only `static/js/main.js` for modal handling

## Design System (CSS Variables)

All styling derives from `:root` variables in `static/css/style.css`:

| Category | Variables |
|----------|-----------|
| Colors (ink) | `--ink`, `--ink-soft`, `--ink-muted`, `--ink-faint` |
| Colors (paper) | `--paper`, `--paper-warm`, `--paper-card` |
| Accents | `--accent` (green), `--accent-2` (gold), `--danger` (red) |
| Borders | `--border`, `--border-soft` |
| Typography | `--font-display` (DM Serif Display), `--font-body` (DM Sans) |
| Sizing | `--max-width` (1200px), `--auth-width` (440px) |
| Border Radius | `--radius-sm` (6px), `--radius-md` (12px), `--radius-lg` (20px) |

### Core Layout Components

- **`.navbar`** - Sticky top nav with brand and auth links
- **`.auth-section` / `.auth-card`** - Centered form container pattern used by login/register/terms/privacy
- **`.hero`** - Centered landing hero with badge, title, subtitle, actions, and mock dashboard visual
- **`.features`** - Three-column feature grid on warm background
- **`.cta-section`** - Centered call-to-action
- **`.footer`** - Dark footer with brand and legal links
- **`.modal-overlay` / `.modal-content`** - Video modal with backdrop blur

## Running the Application

```bash
# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Run development server (port 5001)
python app.py
```

The app will be available at `http://localhost:5001`.

## Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_app.py

# Run with verbose output
pytest -v
```

Test dependencies: `pytest`, `pytest-flask` (already in requirements.txt)

## Common Development Tasks

### Adding a New Page

1. Create template in `templates/` extending `base.html`
2. Add route in `app.py` using `@app.route("/path")` and `render_template`
3. Update navbar/footer links in `base.html` if needed

### Modifying Styles

Edit `static/css/style.css` - use existing CSS variables for consistency. The design system is intentionally minimal; prefer adding new utility classes over inline styles.

### Adding Client-Side Behavior

Edit `static/js/main.js` - vanilla JS only. Current pattern: `DOMContentLoaded` → query elements → attach event listeners. No build step required.

### Database Changes

Implement in `database/db.py`:
- `get_db()` - return SQLite connection with `row_factory` and foreign keys
- `init_db()` - create tables with `CREATE TABLE IF NOT EXISTS`
- `seed_db()` - insert sample data for development

## Routes (app.py)

| Route | Template | Description |
|-------|----------|-------------|
| `GET /` | `landing.html` | Public landing page |
| `GET /register` | `register.html` | Registration form |
| `GET /login` | `login.html` | Login form |
| `GET /terms` | `terms.html` | Terms and Conditions |
| `GET /privacy` | `privacy.html` | Privacy Policy |
| `GET /logout` | — | Placeholder |
| `GET /profile` | — | Placeholder |
| `GET /expenses/add` | — | Placeholder |
| `GET /expenses/<id>/edit` | — | Placeholder |
| `GET /expenses/<id>/delete` | — | Placeholder |

## Code Style

### Python (app.py, database/db.py)
- **Indentation**: 4 spaces (no tabs)
- **Line length**: ~100 chars soft limit
- **Imports**: stdlib first, then third-party, then local; grouped with blank lines
- **Functions**: snake_case, type hints where practical
- **Routes**: Group with comment headers (`# ------------------------------------------------------------------ #`)
- **Strings**: Prefer double quotes for consistency with Jinja2

### HTML / Jinja2 Templates
- **Indentation**: 4 spaces
- **Extends first**: `{% extends "base.html" %}` at top
- **Blocks**: Use `{% block name %}...{% endblock %}` for overrideable sections
- **Attributes**: Double quotes, no trailing spaces
- **CSS classes**: Use design system variables via existing utility classes; avoid inline styles

### CSS (static/css/style.css)
- **Variables**: All colors, spacing, radii, fonts defined in `:root`
- **Organization**: Sections separated with `/* ------------------------------------------------------------------ */` comments
- **Naming**: BEM-ish (`.component__element--modifier`) where helpful; otherwise semantic
- **Responsive**: Mobile-first within `@media (max-width: ...)` at file end
- **Units**: `rem` for spacing/typography, `px` for borders/radii/shadows

### JavaScript (static/js/main.js)
- **Vanilla only** — no frameworks, no build step
- **Pattern**: `DOMContentLoaded` → query elements → attach listeners
- **Naming**: camelCase for variables/functions, PascalCase for constructors
- **Event listeners**: Named handler functions for readability/removal
- **ES6+**: `const`/`let`, arrow functions, template literals

## Git Workflow

- Main branch: `main`
- Remote: `origin` (GitHub)
- Commit messages should end with: `Co-Authored-By: Claude Code <noreply@anthropic.com>`

```bash
# Standard commit
git add .
git commit -m "Description of changes"
git push origin main
```