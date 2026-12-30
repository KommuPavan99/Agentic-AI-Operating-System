
import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone


DATABASE_PATH = Path(__file__).resolve().parents[3] / "agentic_os.db"


class WorkflowStore:

    def __init__(self):
        self.initialize_database()

    def get_connection(self):
        connection = sqlite3.connect(DATABASE_PATH)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize_database(self):
        with self.get_connection() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS workflows (
                    workflow_id TEXT PRIMARY KEY,
                    task_name TEXT NOT NULL,
                    status TEXT NOT NULL,
                    total_steps INTEGER NOT NULL,
                    completed_steps INTEGER DEFAULT 0,
                    failed_steps INTEGER DEFAULT 0,
                    final_result TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS workflow_steps (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    workflow_id TEXT NOT NULL,
                    step_id INTEGER NOT NULL,
                    description TEXT NOT NULL,
                    status TEXT NOT NULL,
                    result TEXT,
                    error TEXT,
                    attempts INTEGER DEFAULT 0,
                    FOREIGN KEY(workflow_id)
                        REFERENCES workflows(workflow_id)
                )
            """)

    def create_workflow(self, workflow):

        now = datetime.now(timezone.utc).isoformat()

        with self.get_connection() as connection:

            connection.execute("""
                INSERT INTO workflows (
                    workflow_id,
                    task_name,
                    status,
                    total_steps,
                    completed_steps,
                    failed_steps,
                    final_result,
                    created_at,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                workflow["workflow_id"],
                workflow["task_name"],
                workflow["status"],
                workflow["total_steps"],
                workflow.get("completed_steps", 0),
                workflow.get("failed_steps", 0),
                workflow.get("final_result"),
                now,
                now
            ))

            for step in workflow["steps"]:

                connection.execute("""
                    INSERT INTO workflow_steps (
                        workflow_id,
                        step_id,
                        description,
                        status,
                        result,
                        error,
                        attempts
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    workflow["workflow_id"],
                    step["step_id"],
                    step["description"],
                    step["status"],
                    step.get("result"),
                    step.get("error"),
                    step.get("attempts", 0)
                ))

    def update_workflow(self, workflow):

        now = datetime.now(timezone.utc).isoformat()

        with self.get_connection() as connection:

            connection.execute("""
                UPDATE workflows
                SET status = ?,
                    completed_steps = ?,
                    failed_steps = ?,
                    final_result = ?,
                    updated_at = ?
                WHERE workflow_id = ?
            """, (
                workflow["status"],
                workflow["completed_steps"],
                workflow["failed_steps"],
                workflow.get("final_result"),
                now,
                workflow["workflow_id"]
            ))

            for step in workflow["steps"]:

                connection.execute("""
                    UPDATE workflow_steps
                    SET status = ?,
                        result = ?,
                        error = ?,
                        attempts = ?
                    WHERE workflow_id = ? AND step_id = ?
                """, (
                    step["status"],
                    step.get("result"),
                    step.get("error"),
                    step.get("attempts", 0),
                    workflow["workflow_id"],
                    step["step_id"]
                ))

    def get_workflow(self, workflow_id):

        with self.get_connection() as connection:

            workflow = connection.execute("""
                SELECT * FROM workflows
                WHERE workflow_id = ?
            """, (workflow_id,)).fetchone()

            if not workflow:
                return None

            steps = connection.execute("""
                SELECT * FROM workflow_steps
                WHERE workflow_id = ?
                ORDER BY step_id
            """, (workflow_id,)).fetchall()

        result = dict(workflow)
        result["steps"] = [dict(step) for step in steps]

        return result

    def get_all_workflows(self, limit=50):

        with self.get_connection() as connection:

            rows = connection.execute("""
                SELECT * FROM workflows
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,)).fetchall()

        return [dict(row) for row in rows]
