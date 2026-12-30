from uuid import uuid4
from datetime import datetime, timezone


class Workflow:

    def __init__(self, task_name: str, steps: list):

        self.workflow_id = str(uuid4())
        self.task_name = task_name
        self.steps = steps

        self.status = "Pending"
        self.created_at = datetime.now(timezone.utc)

        self.completed_steps = 0
        self.results = []

    def update_status(self, status: str):
        self.status = status

    def add_result(self, step: str, result: str):

        self.results.append({
            "step": step,
            "result": result
        })

        self.completed_steps += 1