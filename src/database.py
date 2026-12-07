import os
import sqlite3
from datetime import datetime
from constants import DB_NAME, EMOTIONS_LIST


class Database: 
    def __init__(self):
        storage_dir = os.getenv("FLET_APP_STORAGE_DATA", ".")
        self.db_path = os.path.join(storage_dir, DB_NAME)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS emotions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE
                );
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS daily_entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    entry_date TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL
                );
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS entry_emotions (
                    entry_id INTEGER,
                    emotion_id INTEGER,
                    PRIMARY KEY (entry_id, emotion_id),
                    FOREIGN KEY (entry_id) REFERENCES daily_entries(id),
                    FOREIGN KEY (emotion_id) REFERENCES emotions(id)
                );
            """)

            conn.executemany(
                "INSERT OR IGNORE INTO emotions (name) VALUES (?);",
                [(name,) for name in EMOTIONS_LIST]
            )

    def get_all_emotions(self) -> list[tuple[int, str]]:
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT id, name FROM emotions ORDER BY id;")
            return cursor.fetchall()

    def has_entry_today(self) -> bool:
        today_str = datetime.now().strftime("%Y-%m-%d")
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT 1 FROM daily_entries WHERE entry_date = ? LIMIT 1;",
                (today_str,)
            )
            return cursor.fetchone() is not None

    def save_today_entry(self, emotion_ids: list[int]):
        now = datetime.now()
        today_str = now.strftime("%Y-%m-%d")
        created_at_str = now.strftime("%Y-%m-%d %H:%M:%S")

        with self._get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO daily_entries (entry_date, created_at) VALUES (?, ?);",
                (today_str, created_at_str)
            )

            entry_id = cursor.lastrowid

            conn.executemany(
                "INSERT INTO entry_emotions (entry_id, emotion_id) VALUES (?, ?);",
                [(entry_id, emo_id) for emo_id in emotion_ids]
            )

    def get_history(self) -> list[tuple[str, str]]:
        with self._get_connection() as conn:
            cursor = conn.execute("""
                SELECT d.entry_date, GROUP_CONCAT(e.name, ', ')
                FROM daily_entries d
                JOIN entry_emotions ee ON d.id = ee.entry_id
                JOIN emotions e ON ee.emotion_id = e.id
                GROUP BY d.id
                ORDER BY d.entry_date DESC;
        """)
            return cursor.fetchall()