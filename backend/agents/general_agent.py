
import logging

from backend.agents.base_agent import BaseAgent
from backend.agents.llm_client import LLMClient
from backend.components.knowledge_intelligence.knowledge_manager import (
    KnowledgeManager
)


logger = logging.getLogger(__name__)


class GeneralAgent(BaseAgent):

    def __init__(self):
        super().__init__(name="General Assistant Agent")

        self.description = (
            "Handles general questions using an LLM "
            "with retrieval-augmented knowledge when available."
        )

        self.llm = LLMClient()

        # Lazy initialization: load the embedding model
        # only when the first general request is received.
        self.knowledge_manager = None

        # Metadata from the most recent request.
        self.last_knowledge_sources = []
        self.last_retrieval_status = "NOT_PERFORMED"

        self.top_k = 3
        self.minimum_relevance_score = 0.35

    def get_knowledge_manager(self):

        if self.knowledge_manager is None:
            self.knowledge_manager = KnowledgeManager()

        return self.knowledge_manager

    def retrieve_knowledge(self, message):

        self.last_knowledge_sources = []
        self.last_retrieval_status = "NOT_PERFORMED"

        try:

            manager = self.get_knowledge_manager()

            result = manager.search_knowledge(
                query=message,
                top_k=self.top_k
            )

            retrieved_results = result.get("results", [])

            # Discard results below the minimum similarity threshold.
            relevant_results = [
                item
                for item in retrieved_results
                if item.get("relevance_score", 0)
                >= self.minimum_relevance_score
            ]

            self.last_knowledge_sources = [
                {
                    "document_id": item["document_id"],
                    "document_title": item["document_title"],
                    "category": item["category"],
                    "relevance_score": item["relevance_score"]
                }
                for item in relevant_results
            ]

            if not relevant_results:
                self.last_retrieval_status = "NO_RELEVANT_KNOWLEDGE"
                return ""

            self.last_retrieval_status = "SUCCESS"

            knowledge_context = "\n\n".join(
                [
                    (
                        f"Source: {item['document_title']}\n"
                        f"Category: {item['category']}\n"
                        f"Content: {item['content']}"
                    )
                    for item in relevant_results
                ]
            )

            return knowledge_context

        except Exception:

            # Knowledge retrieval failure should not prevent
            # the General Assistant from answering normally.
            self.last_retrieval_status = "RETRIEVAL_FAILED"

            logger.exception(
                "Knowledge retrieval failed. "
                "Continuing without retrieved knowledge."
            )

            return ""

    def execute(self, message, context=""):

        try:

            # Step 1: Retrieve relevant knowledge.
            knowledge_context = self.retrieve_knowledge(message)

            # Step 2: Combine conversational memory and
            # retrieved knowledge without mixing their roles.
            augmented_context = (
                f"CONVERSATION MEMORY:\n{context or 'No previous context.'}"
                "\n\n"
                f"RETRIEVED KNOWLEDGE:\n"
                f"{knowledge_context or 'No relevant knowledge was retrieved.'}"
            )

            # Step 3: Generate the final response.
            return self.llm.generate(
                message=message,
                context=augmented_context
            )

        except Exception as error:

            raise RuntimeError(
                f"General Assistant LLM execution failed: {error}"
            ) from error
