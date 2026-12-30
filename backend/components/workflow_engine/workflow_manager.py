
from uuid import uuid4

from backend.components.workflow_engine.workflow_store import WorkflowStore
from backend.components.workflow_engine.workflow_status import (
    WorkflowStatus,
    StepStatus
)


class WorkflowManager:

    def __init__(self):
        self.store = WorkflowStore()

    def create_workflow(self, task_name, steps, max_retries=2):

        workflow_id = str(uuid4())

        workflow = {
            "workflow_id": workflow_id,
            "task_name": task_name,
            "status": WorkflowStatus.PENDING.value,
            "total_steps": len(steps),
            "completed_steps": 0,
            "failed_steps": 0,
            "final_result": None,
            "max_retries": max_retries,
            "steps": []
        }

        for index, description in enumerate(steps, start=1):

            workflow["steps"].append({
                "step_id": index,
                "description": description,
                "status": StepStatus.PENDING.value,
                "result": None,
                "error": None,
                "attempts": 0
            })

        self.store.create_workflow(workflow)

        return workflow

    def get_workflow(self, workflow_id):
        return self.store.get_workflow(workflow_id)

    def get_all_workflows(self, limit=50):
        return self.store.get_all_workflows(limit)

    def update_workflow(self, workflow):
        self.store.update_workflow(workflow)

    def update_step(
        self,
        workflow,
        step_id,
        status,
        result=None,
        error=None,
        attempts=None
    ):

        for step in workflow["steps"]:

            if step["step_id"] == step_id:

                step["status"] = status

                if result is not None:
                    step["result"] = result

                if error is not None:
                    step["error"] = error

                if attempts is not None:
                    step["attempts"] = attempts

                break

        workflow["completed_steps"] = sum(
            step["status"] == StepStatus.COMPLETED.value
            for step in workflow["steps"]
        )

        workflow["failed_steps"] = sum(
            step["status"] == StepStatus.FAILED.value
            for step in workflow["steps"]
        )

        self.update_workflow(workflow)

        return workflow
