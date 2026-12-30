import sqlite3

from uuid import uuid4
from pathlib import Path
from datetime import datetime, timezone


DATABASE_PATH = Path(__file__).resolve().parents[3] / "agentic_os.db"


class ApprovalManager:

    def __init__(self):
        self.initialize_database()

    def initialize_database(self):

        with sqlite3.connect(DATABASE_PATH) as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS approvals (
                    approval_id TEXT PRIMARY KEY,
                    action TEXT NOT NULL,
                    requested_by TEXT NOT NULL,
                    status TEXT NOT NULL,
                    reviewed_by TEXT,
                    created_at TEXT NOT NULL,
                    reviewed_at TEXT
                )
            """)

    def create_request(self, action, requested_by):

        approval_id = str(uuid4())

        timestamp = datetime.now(timezone.utc).isoformat()

        with sqlite3.connect(DATABASE_PATH) as connection:

            connection.execute("""
                INSERT INTO approvals
                (approval_id, action, requested_by, status, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                approval_id,
                action,
                requested_by,
                "Pending",
                timestamp
            ))

        return {
            "approval_id": approval_id,
            "action": action,
            "status": "Pending"
        }

    def review_request(self, approval_id, reviewer, decision):

        if decision not in ["Approved", "Rejected"]:
            raise ValueError("Invalid approval decision.")

        timestamp = datetime.now(timezone.utc).isoformat()

        with sqlite3.connect(DATABASE_PATH) as connection:

            cursor = connection.execute("""
                UPDATE approvals
                SET status = ?, reviewed_by = ?, reviewed_at = ?
                WHERE approval_id = ? AND status = 'Pending'
            """, (
                decision,
                reviewer,
                timestamp,
                approval_id
            ))

            if cursor.rowcount == 0:
                return None

        return {
            "approval_id": approval_id,
            "status": decision,
            "reviewed_by": reviewer
        }

    def get_requests(self):

        with sqlite3.connect(DATABASE_PATH) as connection:

            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT * FROM approvals
                ORDER BY created_at DESC
            """).fetchall()

        return [dict(row) for row in rows]