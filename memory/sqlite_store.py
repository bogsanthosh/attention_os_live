import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = "attention_os.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS screen_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            window_title TEXT,
            screen_text TEXT,
            image_path TEXT,
            intent TEXT,
            confidence REAL,
            suggestion TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_event(
    window_title: str,
    screen_text: str,
    image_path: str,
    intent: str,
    confidence: float,
    suggestion: str
):
    init_db()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO screen_events (
            timestamp,
            window_title,
            screen_text,
            image_path,
            intent,
            confidence,
            suggestion
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        window_title,
        screen_text,
        image_path,
        intent,
        confidence,
        suggestion
    ))

    conn.commit()
    conn.close()


def get_events(limit: int = 50):
    init_db()

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM screen_events
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows][::-1]


def clear_events():
    init_db()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM screen_events")

    conn.commit()
    conn.close()