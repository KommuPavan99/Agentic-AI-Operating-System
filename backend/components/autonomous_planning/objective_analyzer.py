from backend.agents.llm_client import LLMClient


class ObjectiveAnalyzer:

    def __init__(self):
        self.llm = LLMClient()

    def analyze(self, objective: str):

        prompt = f"""
        You are an autonomous planning engine.

        Analyze the following user objective.

        Objective:
        {objective}

        Identify:
        1. Main goal
        2. Expected outcome
        3. Important requirements
        4. Major activities required

        Return a clear and structured analysis.
        """

        response = self.llm.generate(prompt)

        return {
            "objective": objective,
            "analysis": response
        }