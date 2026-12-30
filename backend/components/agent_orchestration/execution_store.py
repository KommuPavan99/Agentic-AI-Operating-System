
import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone


DATABASE_PATH = (
    Path(__file__).resolve().parents[3] / "agentic_os.db"
)


class ExecutionStore:

    def __init__(self):
        self.initialize_database()

    def get_connection(self):
        connection = sqlite3.connect(DATABASE_PATH)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize_database(self):
        with self.get_connection() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS agent_executions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    message TEXT NOT NULL,
                    intent TEXT,
                    selected_agent TEXT,
                    result TEXT,
                    status TEXT NOT NULL,
                    error TEXT,
                    execution_time REAL,
                    created_at TEXT NOT NULL
                )
            """)

    def save_execution(
        self,
        message,
        intent=None,
        selected_agent=None,
        result=None,
        status="success",
        error=None,
        execution_time=None
    ):
        created_at = datetime.now(
            timezone.utc
        ).isoformat()

        with self.get_connection() as connection:
            cursor = connection.execute("""
                INSERT INTO agent_executions (
                    message,
                    intent,
                    selected_agent,
                    result,
                    status,
                    error,
                    execution_time,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                message,
                intent,
                selected_agent,
                result,
                status,
                error,
                execution_time,
                created_at
            ))

            return cursor.lastrowid

    def get_executions(self, limit=50):
        with self.get_connection() as connection:
            rows = connection.execute("""
                SELECT *
                FROM agent_executions
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()

        return [dict(row) for row in rows]

    def get_execution(self, execution_id):
        with self.get_connection() as connection:
            row = connection.execute("""
                SELECT *
                FROM agent_executions
                WHERE id = ?
            """, (execution_id,)).fetchone()

        return dict(row) if row else None
