import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone


DATABASE_PATH = Path(__file__).resolve().parents[3] / "agentic_os.db"


class AuditLogger:

    def __init__(self):
        self.initialize_database()

    def get_connection(self):
        return sqlite3.connect(DATABASE_PATH)

    def initialize_database(self):

        with self.get_connection() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    actor TEXT NOT NULL,
                    action TEXT NOT NULL,
                    resource TEXT NOT NULL,
                    status TEXT NOT NULL,
                    details TEXT,
                    created_at TEXT NOT NULL
                )
            """)

    def log_activity(
        self,
        actor,
        action,
        resource,
        status,
        details=None
    ):

        timestamp = datetime.now(timezone.utc).isoformat()

        with self.get_connection() as connection:
            connection.execute("""
                INSERT INTO audit_logs
                (actor, action, resource, status, details, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                actor,
                action,
                resource,
                status,
                json.dumps(details or {}),
                timestamp
            ))

    def get_logs(self, limit=50):

        with self.get_connection() as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT *
                FROM audit_logs
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()

        return [
            {
                **dict(row),
                "details": json.loads(row["details"] or "{}")
            }
            for row in rows
        ]