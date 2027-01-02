## Summary

Implements the profile page — the first logged-in-only page in the Spendly roadmap (Step 4).

## Changes

### Backend (app.py)
- Added `login_required` inline guard to `/profile` route
- Fetches user info, summary stats (total spent, transaction count, largest expense, top category), recent transactions (5), and category breakdown from database
- Formats `created_at` as human-readable date (e.g., "January 15, 2025")
- Redirects `/login` to `/profile` instead of `/landing`

### Frontend
- **templates/profile.html**: New template extending base.html with:
  - User info card (name, email, member since) with Lucide icons
  - 4 summary stat cards with icons, hover effects, tabular numbers
  - Transaction history table with category badges, hover highlighting
  - Category breakdown with category-specific icons (utensils, bus, film, etc.)
- **templates/base.html**: Added Lucide CDN script
- **static/css/style.css**: New styles for `.profile-section`, `.stats-grid`, `.stat-card`, `.tx-table`, `.category-breakdown`, `.category-badge`, hover states

### Tests
- **tests/test_profile.py**: 7 new tests covering access control, content rendering, navbar state, date format, semantic HTML, session hygiene, demo user
- **tests/test_login_logout.py**: Updated 2 tests for `/profile` redirect target

## Design System Compliance
- Uses only CSS variables (no hardcoded hex colors)
- Follows existing `.auth-section` / `.auth-card` pattern from auth pages
- 8px grid spacing, consistent border radius, subtle shadows
- Lucide icons with semantic meaning
- Tabular numbers for financial amounts

## Verification
- All 27 tests pass
- Manual verification: demo user profile shows seeded data correctly

🤖 Generated with [Claude Code](https://claude.com/claude-code)