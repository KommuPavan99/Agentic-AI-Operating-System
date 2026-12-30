from backend.components.workflow_engine.workflow import Workflow
from backend.components.agent_orchestration.orchestrator import AgentOrchestrator


class WorkflowExecutor:

    def __init__(self):

        self.orchestrator = AgentOrchestrator()
        self.workflows = {}

    def execute_workflow(
        self,
        task_name: str,
        steps: list,
        max_retries: int = 2
    ):

        workflow = Workflow(task_name, steps)

        self.workflows[workflow.workflow_id] = workflow

        workflow.update_status("Running")

        for step_number, step in enumerate(steps, start=1):

            success = False
            attempt = 0

            while attempt <= max_retries:

                try:

                    result = self.orchestrator.process_request(step)

                    workflow.add_result(
                        step,
                        result["result"]
                    )

                    success = True
                    break

                except Exception as error:

                    attempt += 1

            if not success:

                workflow.update_status("Failed")
                break

        else:

            workflow.update_status("Completed")

        return {
            "workflow_id": workflow.workflow_id,
            "task_name": workflow.task_name,
            "status": workflow.status,
            "total_steps": len(steps),
            "completed_steps": workflow.completed_steps,
            "results": workflow.results
        }

    def get_workflow(self, workflow_id: str):

        workflow = self.workflows.get(workflow_id)

        if not workflow:
            return None

        return {
            "workflow_id": workflow.workflow_id,
            "task_name": workflow.task_name,
            "status": workflow.status,
            "completed_steps": workflow.completed_steps,
            "total_steps": len(workflow.steps),
            "results": workflow.results
        }