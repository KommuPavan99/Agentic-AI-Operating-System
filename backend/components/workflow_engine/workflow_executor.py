
from backend.components.agent_orchestration.orchestrator import (
    AgentOrchestrator
)

from backend.components.workflow_engine.workflow_manager import (
    WorkflowManager
)

from backend.components.workflow_engine.workflow_status import (
    WorkflowStatus,
    StepStatus
)


class WorkflowExecutor:

    def __init__(self):
        self.orchestrator = AgentOrchestrator()
        self.manager = WorkflowManager()

    def execute_workflow(
        self,
        task_name,
        steps,
        max_retries=2
    ):

        # Create and persist the workflow
        workflow = self.manager.create_workflow(
            task_name=task_name,
            steps=steps,
            max_retries=max_retries
        )

        workflow["status"] = WorkflowStatus.RUNNING.value
        self.manager.update_workflow(workflow)

        previous_results = []

        total_steps = len(workflow["steps"])

        try:

            for step in workflow["steps"]:

                step["status"] = StepStatus.RUNNING.value
                self.manager.update_workflow(workflow)

                attempts = 0
                success = False
                last_error = None

                while attempts <= max_retries:

                    attempts += 1

                    try:

                        # -------------------------------------
                        # BUILD WORKFLOW CONTEXT
                        # -------------------------------------

                        context_parts = [
                            "OVERALL WORKFLOW OBJECTIVE:\n"
                            f"{task_name}",

                            "WORKFLOW EXECUTION INSTRUCTIONS:\n"
                            "You are executing one step of a larger "
                            "multi-step workflow. Understand the "
                            "overall objective and complete the "
                            "current step in support of that objective. "
                            "Do not treat the step as an unrelated "
                            "standalone question. Build on previous "
                            "completed steps when relevant. Provide "
                            "specific, useful and actionable output. "
                            "Avoid unnecessary clarification questions. "
                            "If some details are missing, make reasonable "
                            "assumptions and state them."
                        ]

                        if previous_results:

                            context_parts.append(
                                "PREVIOUSLY COMPLETED WORKFLOW STEPS:\n"
                                + "\n\n".join(previous_results)
                            )

                        else:

                            context_parts.append(
                                "This is the first step. "
                                "There are no previous step results."
                            )

                        context = "\n\n".join(context_parts)

                        # -------------------------------------
                        # BUILD CURRENT STEP INSTRUCTION
                        # -------------------------------------

                        message = (
                            f"Overall workflow objective: {task_name}\n\n"
                            f"Current execution step: "
                            f"{step['step_id']} of {total_steps}\n\n"
                            f"Current step name and instruction:\n"
                            f"{step['description']}\n\n"
                            "Complete this step in a way that directly "
                            "contributes to the overall workflow objective. "
                            "Provide a detailed and relevant result."
                        )

                        # -------------------------------------
                        # EXECUTE THROUGH AGENT ORCHESTRATOR
                        # -------------------------------------

                        response = self.orchestrator.process_request(
                            message=message,
                            context=context
                        )

                        if not isinstance(response, dict):
                            raise RuntimeError(
                                "Agent Orchestrator returned an "
                                "unexpected response format."
                            )

                        if "result" not in response:
                            raise RuntimeError(
                                "Agent Orchestrator response "
                                "does not contain a result."
                            )

                        result = response["result"]

                        if result is None or not str(result).strip():
                            raise RuntimeError(
                                "General Assistant returned an empty result."
                            )

                        result = str(result)

                        # -------------------------------------
                        # SAVE SUCCESSFUL STEP
                        # -------------------------------------

                        self.manager.update_step(
                            workflow=workflow,
                            step_id=step["step_id"],
                            status=StepStatus.COMPLETED.value,
                            result=result,
                            attempts=attempts
                        )

                        # Add result to context for the next step
                        previous_results.append(
                            f"Step {step['step_id']}: "
                            f"{step['description']}\n"
                            f"Result:\n{result}"
                        )

                        success = True
                        break

                    except Exception as error:

                        last_error = str(error)

                # -------------------------------------
                # HANDLE FAILED STEP
                # -------------------------------------

                if not success:

                    self.manager.update_step(
                        workflow=workflow,
                        step_id=step["step_id"],
                        status=StepStatus.FAILED.value,
                        error=last_error,
                        attempts=attempts
                    )

                    workflow["status"] = WorkflowStatus.FAILED.value

                    workflow["final_result"] = (
                        f"Workflow failed at step "
                        f"{step['step_id']}: "
                        f"{step['description']}\n"
                        f"Error: {last_error}"
                    )

                    self.manager.update_workflow(workflow)

                    break

            else:

                # -------------------------------------
                # ALL STEPS COMPLETED SUCCESSFULLY
                # -------------------------------------

                workflow["status"] = WorkflowStatus.COMPLETED.value

                workflow["final_result"] = (
                    "\n\n".join(previous_results)
                )

                self.manager.update_workflow(workflow)

        except Exception as error:

            workflow["status"] = WorkflowStatus.FAILED.value

            workflow["final_result"] = (
                f"Workflow failed: {str(error)}"
            )

            self.manager.update_workflow(workflow)

            raise

        return self.manager.get_workflow(
            workflow["workflow_id"]
        )

    def get_workflow(self, workflow_id):

        return self.manager.get_workflow(workflow_id)

    def get_all_workflows(self, limit=50):

        return self.manager.get_all_workflows(limit)
