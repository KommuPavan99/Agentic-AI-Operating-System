from backend.agents.llm_client import LLMClient


class DependencyAnalyzer:

    def __init__(self):
        self.llm = LLMClient()

    def analyze(self, tasks):

        task_details = "\n".join(
            f"{i + 1}. {task['task_name']}: {task['description']}"
            for i, task in enumerate(tasks)
        )

        prompt = f"""
        Analyze the dependencies between these tasks.

        Tasks:
        {task_details}

        Return ONLY a JSON object in this format:

        {{
            "dependencies": [
                {{
                    "task_number": 1,
                    "depends_on": []
                }},
                {{
                    "task_number": 2,
                    "depends_on": [1]
                }}
            ]
        }}

        Rules:
        - Use task numbers starting from 1.
        - A task can depend only on earlier tasks.
        - Do not create circular dependencies.
        - Include every task exactly once.
        - Return valid JSON only.
        """

        return self.llm.generate(prompt)