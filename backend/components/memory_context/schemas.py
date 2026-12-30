
from pydantic import BaseModel, Field
from typing import Optional, List


class MemoryRequest(BaseModel):

    session_id: Optional[str] = None

    message: str = Field(
        ...,
        min_length=1
    )


class KnowledgeSource(BaseModel):

    document_id: str
    document_title: str
    category: str
    relevance_score: float


class KnowledgeRetrieval(BaseModel):

    status: str = "NOT_PERFORMED"

    total_sources: int = 0

    sources: List[KnowledgeSource] = Field(
        default_factory=list
    )


class MemoryResponse(BaseModel):

    session_id: str
    message: str
    response: str
    retrieved_context: int
    status: str

    knowledge_retrieval: KnowledgeRetrieval = Field(
        default_factory=KnowledgeRetrieval
    )
