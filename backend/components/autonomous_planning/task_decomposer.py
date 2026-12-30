
import json

from backend.agents.llm_client import LLMClient


class TaskDecomposer:

    def __init__(self):
        self.llm = LLMClient()

    def _extract_json(self, response):

        if not isinstance(response, str) or not response.strip():
            raise ValueError("LLM returned an empty response")

        # Remove Markdown code fences if present.
        cleaned = response.strip()
        cleaned = cleaned.replace("```json", "").replace("```JSON", "")
        cleaned = cleaned.replace("```", "").strip()

        # Find and parse the first valid JSON object containing tasks.
        for start in range(len(cleaned)):

            if cleaned[start] != "{":
                continue

            depth = 0
            inside_string = False
            escaped = False

            for index in range(start, len(cleaned)):

                char = cleaned[index]

                if inside_string:

                    if escaped:
                        escaped = False

                    elif char == "\\":
                        escaped = True

                    elif char == '"':
                        inside_string = False

                else:

                    if char == '"':
                        inside_string = True

                    elif char == "{":
                        depth += 1

                    elif char == "}":
                        depth -= 1

                        if depth == 0:

                            json_text = cleaned[start:index + 1]

                            try:
                                data = json.loads(json_text)

                                if (
                                    isinstance(data, dict)
                                    and isinstance(data.get("tasks"), list)
                                ):
                                    return data

                            except json.JSONDecodeError:
                                break

                            break

        raise ValueError(
            "No valid JSON object containing a tasks list was found "
            "in the LLM response."
        )

    def decompose(self, objective: str, analysis: str):

        prompt = f"""
You are a professional autonomous task decomposition engine.

OBJECTIVE:
{objective}

ANALYSIS:
{analysis}

Your task is to divide the objective into 3 to 7 logical,
actionable tasks.

STRICT OUTPUT RULES:
1. Return exactly ONE JSON object.
2. Do not return multiple JSON objects.
3. Do not repeat the JSON response.
4. Do not include explanations before or after the JSON.
5. Do not use Markdown code fences.
6. Use exactly the keys task_name and description.
7. Both values must be strings.
8. Keep each value concise and on a single line.

Required JSON structure:

{{
    "tasks": [
        {{
            "task_name": "Analyze requirements",
            "description": "Identify the objective and expected outcomes."
        }},
        {{
            "task_name": "Research information",
            "description": "Collect relevant information and technical references."
        }},
        {{
            "task_name": "Prepare final output",
            "description": "Organize findings into the requested deliverable."
        }}
    ]
}}
"""

        response = self.llm.generate(prompt)

        try:

            data = self._extract_json(response)
            tasks = data.get("tasks")

            if not isinstance(tasks, list):
                raise ValueError("Missing tasks list")

            if not 3 <= len(tasks) <= 7:
                raise ValueError(
                    f"Expected 3 to 7 tasks, but received {len(tasks)}"
                )

            validated_tasks = []

            for index, task in enumerate(tasks, start=1):

                if not isinstance(task, dict):
                    raise ValueError(
                        f"Task {index} must be a JSON object"
                    )

                task_name = task.get("task_name")
                description = task.get("description")

                if not isinstance(task_name, str):
                    raise ValueError(
                        f"Task {index}: Missing or invalid task_name"
                    )

                if not isinstance(description, str):
                    raise ValueError(
                        f"Task {index}: Missing or invalid description"
                    )

                task_name = " ".join(task_name.split())
                description = " ".join(description.split())

                if not task_name or not description:
                    raise ValueError(
                        f"Task {index}: Task name or description is empty"
                    )

                validated_tasks.append({
                    "task_name": task_name,
                    "description": description
                })

            return validated_tasks

        except (ValueError, TypeError) as error:

            raise ValueError(
                f"Task decomposition failed: {error}"
            ) from error
