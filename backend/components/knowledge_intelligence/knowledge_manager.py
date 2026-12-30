
from uuid import uuid4

from backend.components.knowledge_intelligence.document_processor import (
    DocumentProcessor
)

from backend.components.knowledge_intelligence.text_chunker import (
    TextChunker
)

from backend.components.knowledge_intelligence.embedding_service import (
    EmbeddingService
)

from backend.components.knowledge_intelligence.vector_store import (
    VectorStore
)


class KnowledgeManager:

    def __init__(self):

        self.document_processor = DocumentProcessor()

        self.text_chunker = TextChunker(
            chunk_size=500,
            chunk_overlap=100
        )

        self.embedding_service = EmbeddingService()

        self.vector_store = VectorStore()

    def ingest_document(
        self,
        title: str,
        content: str,
        category: str = "General"
    ):

        if not title or not title.strip():
            raise ValueError("Document title cannot be empty")

        if not category or not category.strip():
            raise ValueError("Document category cannot be empty")

        cleaned_content = self.document_processor.clean_text(
            content
        )

        if not cleaned_content:
            raise ValueError("Document content cannot be empty")

        chunks = self.text_chunker.split_text(
            cleaned_content
        )

        if not chunks:
            raise ValueError("No chunks generated from document")

        document_id = str(uuid4())

        embeddings = self.embedding_service.embed_documents(
            chunks
        )

        chunk_ids = [
            f"{document_id}_chunk_{index + 1}"
            for index in range(len(chunks))
        ]

        metadatas = [
            {
                "document_id": document_id,
                "document_title": title.strip(),
                "category": category.strip(),
                "chunk_index": index
            }
            for index in range(len(chunks))
        ]

        total_chunks = self.vector_store.add_chunks(
            chunk_ids=chunk_ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas
        )

        return {
            "document_id": document_id,
            "document_title": title.strip(),
            "category": category.strip(),
            "total_chunks": total_chunks,
            "status": "INDEXED",
            "message": "Knowledge document successfully indexed."
        }

    def ingest_file(
        self,
        file_path: str,
        category: str = "General"
    ):

        from pathlib import Path

        path = Path(file_path)

        content = self.document_processor.extract_text(
            str(path)
        )

        return self.ingest_document(
            title=path.stem,
            content=content,
            category=category
        )

    def search_knowledge(
        self,
        query: str,
        top_k: int = 5,
        category=None
    ):

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query cannot be empty")

        if not 1 <= top_k <= 20:
            raise ValueError("top_k must be between 1 and 20")

        query_embedding = self.embedding_service.embed_query(
            query
        )

        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k,
            category=category
        )

        formatted_results = []

        for result in results:

            metadata = result["metadata"]

            formatted_results.append({
                "document_id": metadata["document_id"],
                "document_title": metadata["document_title"],
                "category": metadata["category"],
                "content": result["content"],
                "relevance_score": round(
                    result["relevance_score"],
                    4
                )
            })

        return {
            "query": query,
            "total_results": len(formatted_results),
            "results": formatted_results
        }

    def get_knowledge_statistics(self):

        return {
            "total_indexed_chunks": self.vector_store.count()
        }
