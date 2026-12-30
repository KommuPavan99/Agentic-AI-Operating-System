import json
import re

from backend.components.autonomous_planning.objective_analyzer import (
    ObjectiveAnalyzer
)

from backend.components.autonomous_planning.task_decomposer import (
    TaskDecomposer
)

from backend.components.autonomous_planning.dependency_analyzer import (
    DependencyAnalyzer
)

from backend.components.autonomous_planning.plan_generator import (
    PlanGenerator
)

from backend.components.autonomous_planning.plan_validator import (
    PlanValidator
)


class PlanningManager:

    def __init__(self):
        self.objective_analyzer = ObjectiveAnalyzer()
        self.task_decomposer = TaskDecomposer()
        self.dependency_analyzer = DependencyAnalyzer()
        self.plan_generator = PlanGenerator()
        self.plan_validator = PlanValidator()

    def create_plan(self, objective):

        analysis_result = self.objective_analyzer.analyze(objective)

        tasks = self.task_decomposer.decompose(
            objective,
            analysis_result["analysis"]
        )

        dependency_response = self.dependency_analyzer.analyze(tasks)

        match = re.search(
            r"\{.*\}",
            dependency_response,
            re.DOTALL
        )

        if not match:
            raise ValueError("Invalid dependency response")

        dependency_data = json.loads(match.group())

        dependencies = dependency_data.get("dependencies")

        if not isinstance(dependencies, list):
            raise ValueError("Invalid dependency structure")

        expected_numbers = set(range(1, len(tasks) + 1))
        received_numbers = [
            item.get("task_number")
            for item in dependencies
            if isinstance(item, dict)
        ]

        if (
            len(dependencies) != len(tasks)
            or set(received_numbers) != expected_numbers
            or len(received_numbers) != len(set(received_numbers))
        ):
            raise ValueError("Dependencies must include every task exactly once")

        for item in dependencies:
            if not isinstance(item.get("depends_on"), list):
                raise ValueError("Invalid dependency list")

            for dependency in item["depends_on"]:
                if (
                    not isinstance(dependency, int)
                    or isinstance(dependency, bool)
                    or dependency not in expected_numbers
                    or dependency >= item["task_number"]
                ):
                    raise ValueError("Invalid task dependency")

        plan = self.plan_generator.generate(
            objective,
            tasks,
            dependencies
        )

        self.plan_validator.validate(plan)

        return {
            **plan,
            "reasoning": analysis_result["analysis"]
        }