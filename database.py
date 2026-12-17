
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "food_inspection_v2.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_database():
    conn = get_connection()

    try:
        schema = (BASE_DIR / "Schema.sql").read_text(
            encoding="utf-8"
        )

        conn.executescript(schema)
        conn.commit()

    finally:
        conn.close()


if __name__ == "__main__":
    create_database()
    print("Food database ready.")
