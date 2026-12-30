
from pydantic import BaseModel, Field
from typing import List, Optional


class KnowledgeDocumentRequest(BaseModel):
    title: str = Field(
        ...,
        min_length=2,
        description="Knowledge document title"
    )

    content: str = Field(
        ...,
        min_length=10,
        description="Text content of the knowledge document"
    )

    category: str = Field(
        default="General",
        description="Knowledge category"
    )


class KnowledgeSearchRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=2,
        description="Knowledge retrieval query"
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Maximum number of results"
    )

    category: Optional[str] = None


class KnowledgeChunk(BaseModel):
    chunk_id: str
    document_id: str
    document_title: str
    category: str
    content: str
    chunk_index: int


class KnowledgeSearchResult(BaseModel):
    document_id: str
    document_title: str
    category: str
    content: str
    relevance_score: float


class KnowledgeSearchResponse(BaseModel):
    query: str
    total_results: int
    results: List[KnowledgeSearchResult]


class KnowledgeIngestionResponse(BaseModel):
    document_id: str
    document_title: str
    category: str
    total_chunks: int
    status: str
    message: str
