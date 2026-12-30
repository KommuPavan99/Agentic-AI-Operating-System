
from backend.agents.greeting_agent import GreetingAgent
from backend.agents.general_agent import GeneralAgent


class AgentOrchestrator:

    def __init__(self):

        self.agents = {}

        self.register_agent(
            "greeting",
            GreetingAgent()
        )

        self.register_agent(
            "general",
            GeneralAgent()
        )

    def register_agent(self, agent_id, agent):

        if agent_id in self.agents:
            raise ValueError(
                f"Agent '{agent_id}' is already registered."
            )

        self.agents[agent_id] = agent

    def unregister_agent(self, agent_id):

        if agent_id not in self.agents:
            raise ValueError(
                f"Agent '{agent_id}' was not found."
            )

        del self.agents[agent_id]

    def list_agents(self):

        result = []

        for agent_id, agent in self.agents.items():

            result.append({
                "id": agent_id,
                "name": agent.name,
                "description": getattr(
                    agent,
                    "description",
                    "No description available."
                ),
                "status": "registered"
            })

        return result

    def classify_intent(self, message):

        normalized = message.strip().lower()

        greetings = [
            "hi",
            "hello",
            "hey",
            "good morning",
            "good afternoon",
            "good evening"
        ]

        if normalized in greetings:
            return "greeting"

        return "general"

    def process_request(self, message, context=""):

        intent = self.classify_intent(message)

        agent = self.agents.get(intent)

        if agent is None:
            raise ValueError(
                f"No agent registered for intent: {intent}"
            )

        result = agent.execute(
            message=message,
            context=context
        )

        # Default metadata for agents that do not use RAG.
        knowledge_sources = []
        retrieval_status = "NOT_PERFORMED"

        # Collect RAG metadata from the General Assistant Agent.
        if intent == "general":

            knowledge_sources = getattr(
                agent,
                "last_knowledge_sources",
                []
            )

            retrieval_status = getattr(
                agent,
                "last_retrieval_status",
                "NOT_PERFORMED"
            )

        return {
            "message": message,
            "intent": intent,
            "selected_agent": agent.name,
            "result": result,
            "knowledge_retrieval": {
                "status": retrieval_status,
                "total_sources": len(knowledge_sources),
                "sources": knowledge_sources
            },
            "status": "success"
        }
