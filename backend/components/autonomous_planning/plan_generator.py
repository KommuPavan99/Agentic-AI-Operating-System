from uuid import uuid4


class PlanGenerator:

    def generate(self, objective, tasks, dependencies):

        dependency_map = {
            item["task_number"]: item["depends_on"]
            for item in dependencies
        }

        planned_tasks = []

        for index, task in enumerate(tasks, start=1):

            planned_tasks.append({
                "task_id": f"TASK-{index:03d}",
                "task_name": task["task_name"],
                "description": task["description"],
                "sequence": index,
                "dependencies": [
                    f"TASK-{dep:03d}"
                    for dep in dependency_map.get(index, [])
                ],
                "status": "PENDING"
            })

        return {
            "plan_id": str(uuid4()),
            "objective": objective,
            "status": "GENERATED",
            "total_tasks": len(planned_tasks),
            "tasks": planned_tasks
        }