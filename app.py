import os
import sqlite3
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, session, flash
from database.db import get_db, init_db, seed_db
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("landing"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Server-side validation (form also has HTML5 required attributes)
        if not name:
            return render_template("register.html", error="Please enter your full name.", name=name, email=email)
        if not email or "@" not in email or "." not in email.split("@")[-1]:
            return render_template("register.html", error="Please enter a valid email address.", name=name, email=email)
        if len(password) < 8:
            return render_template(
                "register.html",
                error="Password must be at least 8 characters.",
                name=name,
                email=email,
            )
        if password != request.form.get("confirm_password", ""):
            return render_template(
                "register.html",
                error="Passwords do not match.",
                name=name,
                email=email,
            )

        conn = get_db()
        try:
            # Duplicate email check
            cursor = conn.execute("SELECT id FROM users WHERE email = ?", (email,))
            if cursor.fetchone() is not None:
                return render_template(
                    "register.html",
                    error="An account with this email already exists.",
                    name=name,
                    email=email,
                )

            # Insert new user (UNIQUE constraint is the backstop for a race here)
            try:
                conn.execute(
                    "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                    (name, email, generate_password_hash(password)),
                )
                conn.commit()
            except sqlite3.IntegrityError:
                return render_template(
                    "register.html",
                    error="An account with this email already exists.",
                    name=name,
                    email=email,
                )
        finally:
            conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("landing"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db()
        try:
            user = conn.execute(
                "SELECT id, name, password_hash FROM users WHERE email = ?", (email,)
            ).fetchone()
        finally:
            conn.close()

        if user is not None and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            return redirect(url_for("profile"))

        flash("Invalid email or password.")
        return render_template("login.html", email=email)

    return render_template("login.html")


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("landing"))


# ------------------------------------------------------------------ #
# Profile page (Step 4)                                               #
# ------------------------------------------------------------------ #

@app.route("/profile")
def profile():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    try:
        user = conn.execute(
            "SELECT id, name, email, created_at FROM users WHERE id = ?",
            (session["user_id"],)
        ).fetchone()

        if user is None:
            session.clear()
            return redirect(url_for("login"))

        # Summary stats
        stats = conn.execute(
            """
            SELECT
                COALESCE(SUM(amount), 0) as total_spent,
                COUNT(*) as transaction_count,
                MAX(amount) as largest_expense
            FROM expenses
            WHERE user_id = ?
            """,
            (session["user_id"],)
        ).fetchone()

        # Top category
        top_category = conn.execute(
            """
            SELECT category, SUM(amount) as total
            FROM expenses
            WHERE user_id = ?
            GROUP BY category
            ORDER BY total DESC
            LIMIT 1
            """,
            (session["user_id"],)
        ).fetchone()

        # Recent transactions (hardcoded 5 most recent)
        transactions = conn.execute(
            """
            SELECT amount, category, date, description
            FROM expenses
            WHERE user_id = ?
            ORDER BY date DESC, id DESC
            LIMIT 5
            """,
            (session["user_id"],)
        ).fetchall()

        # Category breakdown
        categories = conn.execute(
            """
            SELECT category, SUM(amount) as total, COUNT(*) as count
            FROM expenses
            WHERE user_id = ?
            GROUP BY category
            ORDER BY total DESC
            """,
            (session["user_id"],)
        ).fetchall()

    finally:
        conn.close()

    # Format created_at for display
    try:
        created_dt = datetime.strptime(user["created_at"], "%Y-%m-%d %H:%M:%S")
        created_formatted = created_dt.strftime("%B %d, %Y")
    except (ValueError, TypeError):
        created_formatted = user["created_at"]

    # Format currency helper
    def fmt(amount):
        if amount is None:
            return "$0.00"
        return f"${amount:,.2f}"

    return render_template(
        "profile.html",
        user=user,
        created_formatted=created_formatted,
        stats=stats,
        top_category=top_category,
        transactions=transactions,
        categories=categories,
        fmt=fmt,
    )


@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


if __name__ == "__main__":
    with app.app_context():
        init_db()
        seed_db()
    app.run(debug=True, port=5001)
