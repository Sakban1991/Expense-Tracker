# Spendly

Spendly is a personal expense-tracking web application built with Flask, Jinja2, SQLite, and vanilla JavaScript.

## Features

- User registration and login with password hashing
- Session-based authentication and logout
- A profile dashboard with spending totals, category breakdown, and recent expenses
- A demo account preloaded with sample expenses
- Responsive landing, login, registration, profile, terms, and privacy pages

## Tech Stack

- Python and Flask
- Jinja2 templates
- SQLite
- HTML and CSS
- Vanilla JavaScript
- pytest and pytest-flask

## Getting Started

### Prerequisites

- Python 3.10 or later
- pip

### Installation

From the project root:

```bash
python -m venv venv
```

Activate the virtual environment:

```bash
# Linux/macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### Run the Application

```bash
python app.py
```

Open <http://localhost:5001>.

Starting the application initializes the SQLite database and seeds a demo account if the database has no users.

## Demo Account

Use these credentials to explore the seeded profile data:

- Email: `demo@spendly.com`
- Password: `demo123`

## Testing

Run the test suite with:

```bash
pytest
```

The tests use an isolated temporary SQLite database and cover registration, login, logout, and profile behavior.

## Routes

| Route | Methods | Status |
| --- | --- | --- |
| `/` | GET | Landing page |
| `/register` | GET, POST | User registration |
| `/login` | GET, POST | User login |
| `/logout` | GET | Clear session and return home |
| `/profile` | GET | Authenticated profile dashboard |
| `/terms` | GET | Terms and Conditions |
| `/privacy` | GET | Privacy Policy |
| `/expenses/add` | GET | Placeholder |
| `/expenses/<id>/edit` | GET | Placeholder |
| `/expenses/<id>/delete` | GET | Placeholder |

## Project Structure

```text
.
├── app.py                  # Flask routes and application entry point
├── database/
│   └── db.py               # SQLite connection, schema, and demo data
├── static/
│   ├── css/                # Shared design system and responsive styles
│   └── js/                 # Client-side interactions
├── templates/             # Jinja2 HTML templates
├── tests/                  # pytest test suite
├── requirements.txt        # Python dependencies
└── spendly.db              # Created automatically when the app runs
```

## Database

The application stores data in `spendly.db` by default. The database module creates `users` and `expenses` tables automatically and seeds eight sample expenses for the demo account.

The database file is ignored by Git. Delete it when you want to reset the application to a fresh demo state.

## Environment Configuration

The Flask secret key can be configured with the `SECRET_KEY` environment variable:

```bash
# Linux/macOS
export SECRET_KEY="replace-this-with-a-random-secret"

# Windows PowerShell
$env:SECRET_KEY="replace-this-with-a-random-secret"
```
