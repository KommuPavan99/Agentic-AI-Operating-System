from backend.agents.base_agent import BaseAgent


class GreetingAgent(BaseAgent):

    def __init__(self):
        super().__init__("Greeting Agent")

    def execute(self, message: str, context: str = "") -> str:
        return (
            "Hello! Welcome to Agentic AI OS. "
            "How can I assist you today?"
        )