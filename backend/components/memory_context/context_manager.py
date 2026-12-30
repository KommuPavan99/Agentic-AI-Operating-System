from backend.components.memory_context.memory_store import MemoryStore


class ContextManager:

    def __init__(self):
        self.memory = MemoryStore()

    def save_interaction(
        self,
        session_id,
        user_message,
        assistant_response
    ):

        self.memory.save_message(
            session_id,
            "user",
            user_message
        )

        self.memory.save_message(
            session_id,
            "assistant",
            assistant_response
        )

    def retrieve_context(self, session_id, limit=20):

        history = self.memory.get_history(
            session_id,
            limit
        )

        return history

    def format_context(self, history):

        if not history:
            return "No previous conversation context available."

        formatted = []

        for item in history:
            formatted.append(
                f"{item['role'].upper()}: {item['message']}"
            )

        return "\n".join(formatted)