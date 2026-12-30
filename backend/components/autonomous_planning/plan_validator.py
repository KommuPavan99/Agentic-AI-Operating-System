class PlanValidator:

    def validate(self, plan):

        tasks = plan.get("tasks", [])
        task_ids = {task["task_id"] for task in tasks}

        if not tasks:
            raise ValueError("Plan must contain at least one task")

        if len(task_ids) != len(tasks):
            raise ValueError("Duplicate task IDs found")

        for task in tasks:

            if not task["task_name"].strip():
                raise ValueError("Task name cannot be empty")

            for dependency in task["dependencies"]:

                if dependency not in task_ids:
                    raise ValueError(
                        f"Unknown dependency: {dependency}"
                    )

                if dependency == task["task_id"]:
                    raise ValueError(
                        "A task cannot depend on itself"
                    )

                dependency_task = next(
                    item for item in tasks
                    if item["task_id"] == dependency
                )

                if dependency_task["sequence"] >= task["sequence"]:
                    raise ValueError(
                        "Dependency must appear before dependent task"
                    )

        return True