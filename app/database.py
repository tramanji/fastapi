
import os
import sqlite3

DB_PATH = os.getenv("DB_PATH", "/data/inventory.db")



def get_connection():
    directory = os.path.dirname(DB_PATH)

    if directory:
        os.makedirs(directory, exist_ok=True)

    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row

    return conn


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT DEFAULT ''
            )
        """)


def create_item(name, description):
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO items(name, description) VALUES (?, ?)",
            (name, description)
        )
        return cursor.lastrowid


def get_items():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM items ORDER BY id DESC"
        ).fetchall()

        return [dict(row) for row in rows]


def get_item(item_id):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM items WHERE id = ?",
            (item_id,)
        ).fetchone()

        return dict(row) if row else None


def delete_item(item_id):
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM items WHERE id = ?",
            (item_id,)
        )

        return cursor.rowcount > 0


def update_item(item_id, name, description):

    with get_connection() as conn:

        cursor = conn.execute(
            """
            UPDATE items
            SET name = ?, description = ?
            WHERE id = ?
            """,
            (name, description, item_id)
        )

        return cursor.rowcount > 0

