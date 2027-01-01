import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash
from datetime import date, timedelta


DB_PATH = Path(__file__).parent.parent / "spendly.db"

CATEGORIES = ["Food", "Transport", "Bills", "Health", "Entertainment", "Shopping", "Other"]


def get_db():
    """Open a connection to the SQLite database with row_factory and foreign keys enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create users and expenses tables if they don't exist."""
    conn = get_db()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT (datetime('now'))
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT,
                created_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        conn.commit()
    finally:
        conn.close()


def seed_db():
    """Insert demo user and 8 sample expenses if database is empty."""
    conn = get_db()
    try:
        # Check if users table already has data
        cursor = conn.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] > 0:
            return  # Already seeded

        # Hash password for demo user
        password_hash = generate_password_hash("demo123")

        # Insert demo user
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("Demo User", "demo@spendly.com", password_hash)
        )
        user_id = cursor.lastrowid

        # Current month anchor
        today = date.today()
        first_of_month = date(today.year, today.month, 1)

        # 8 sample expenses covering all 7 categories + one duplicate
        sample_expenses = [
            (user_id, 25.50, "Food", first_of_month + timedelta(days=2), "Lunch with colleagues"),
            (user_id, 45.00, "Transport", first_of_month + timedelta(days=5), "Monthly bus pass"),
            (user_id, 120.00, "Bills", first_of_month + timedelta(days=8), "Electricity bill"),
            (user_id, 65.75, "Health", first_of_month + timedelta(days=11), "Pharmacy - vitamins"),
            (user_id, 89.99, "Entertainment", first_of_month + timedelta(days=14), "Concert tickets"),
            (user_id, 150.00, "Shopping", first_of_month + timedelta(days=17), "New shoes"),
            (user_id, 30.00, "Other", first_of_month + timedelta(days=20), "Gift for friend"),
            (user_id, 18.50, "Food", first_of_month + timedelta(days=23), "Coffee and pastry"),
        ]

        for expense in sample_expenses:
            conn.execute(
                "INSERT INTO expenses (user_id, amount, category, date, description) VALUES (?, ?, ?, ?, ?)",
                expense
            )

        conn.commit()
    finally:
        conn.close()