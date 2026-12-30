import sqlite3
from pathlib import Path
from datetime import datetime, timezone


DATABASE_PATH = Path(__file__).resolve().parents[3] / "agentic_os.db"


class MemoryStore:

    def __init__(self):
        self.initialize_database()

    def get_connection(self):
        return sqlite3.connect(DATABASE_PATH)

    def initialize_database(self):

        with self.get_connection() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    message TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_conversation_session
                ON conversations(session_id, id)
            """)

    def save_message(self, session_id, role, message):

        timestamp = datetime.now(timezone.utc).isoformat()

        with self.get_connection() as connection:
            connection.execute("""
                INSERT INTO conversations
                (session_id, role, message, created_at)
                VALUES (?, ?, ?, ?)
            """, (session_id, role, message, timestamp))

    def get_history(self, session_id, limit=20):

        with self.get_connection() as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT role, message, created_at
                FROM conversations
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT ?
            """, (session_id, limit)).fetchall()

        return [dict(row) for row in reversed(rows)]