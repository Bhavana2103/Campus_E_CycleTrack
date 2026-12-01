import sqlite3
from pathlib import Path


def get_db(database_path):
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(database_path):
    Path(database_path).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = get_db(database_path)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS ewaste_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            weight REAL NOT NULL,
            condition TEXT NOT NULL,
            location TEXT NOT NULL,
            submitted_by TEXT NOT NULL,
            disposal_route TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Submitted',
            created_at TEXT DEFAULT (
                datetime('now', 'localtime')
            )
        )
    """)

    connection.commit()
    connection.close()