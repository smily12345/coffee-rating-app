"""Small, beginner-friendly SQLite helpers for Coffee Rating."""

import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).with_name("coffee_rating.db")

SEED_COFFEES = [
    (
        "Cappuccino",
        "Velvety steamed milk meets rich espresso beneath a cloud of foam.",
        "https://images.unsplash.com/photo-1572442388796-11668a67e53d?auto=format&fit=crop&w=900&q=85",
    ),
    (
        "Espresso",
        "A bold, beautifully concentrated shot with a golden crema.",
        "https://images.unsplash.com/photo-1510707577719-ae7c14805e3a?auto=format&fit=crop&w=900&q=85",
    ),
    (
        "Latte",
        "Smooth espresso and silky milk, finished with a gentle touch of foam.",
        "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?auto=format&fit=crop&w=900&q=85",
    ),
    (
        "Americano",
        "Espresso softened with hot water for a clean, easy-sipping cup.",
        "https://images.unsplash.com/photo-1551030173-122aabc4489c?auto=format&fit=crop&w=900&q=85",
    ),
    (
        "Mocha",
        "A cozy pairing of espresso, chocolate, and creamy steamed milk.",
        "https://images.unsplash.com/photo-1578314675249-a6910f80cc4e?auto=format&fit=crop&w=900&q=85",
    ),
    (
        "Cold Coffee",
        "Chilled, refreshing coffee blended into a creamy pick-me-up.",
        "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?auto=format&fit=crop&w=900&q=85",
    ),
]


def get_connection():
    """Open a connection; callers use it as a context manager to close it."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Create the table and add only missing starter coffees (votes are preserved)."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS coffees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                image_url TEXT,
                votes INTEGER DEFAULT 0
            )
            """
        )
        connection.executemany(
            "INSERT OR IGNORE INTO coffees (name, description, image_url) VALUES (?, ?, ?)",
            SEED_COFFEES,
        )


def get_all_coffees():
    """Return coffee rows as ordinary dictionaries suitable for JSON output."""
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT id, name, description, image_url, votes FROM coffees ORDER BY id"
        ).fetchall()
        return [dict(row) for row in rows]


def vote_for_coffee(coffee_id):
    """Atomically add one vote and return the new total, or None if not found."""
    with get_connection() as connection:
        # The ID is bound as a parameter; SQLite increments the stored value safely.
        cursor = connection.execute(
            "UPDATE coffees SET votes = votes + 1 WHERE id = ?", (coffee_id,)
        )
        if cursor.rowcount == 0:
            return None
        row = connection.execute(
            "SELECT votes FROM coffees WHERE id = ?", (coffee_id,)
        ).fetchone()
        return row["votes"]
