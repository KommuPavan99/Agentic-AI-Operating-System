
import os

from pathlib import Path
import chromadb


class VectorStore:

    def __init__(
        self,
        collection_name="agentic_knowledge"
    ):

        project_root = Path(__file__).resolve().parents[3]

        default_path = (
            project_root / "data" / "knowledge_db"
        )

        database_path = Path(
            os.getenv(
                "KNOWLEDGE_DB_PATH",
                str(default_path)
            )
        )

        database_path.mkdir(
            parents=True,
            exist_ok=True
        )

        self.client = chromadb.PersistentClient(
            path=str(database_path)
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={
                "description": "Agentic AI OS knowledge repository",
                "hnsw:space": "cosine"
            }
        )

    def add_chunks(
        self,
        chunk_ids,
        documents,
        embeddings,
        metadatas
    ):

        if not documents:
            raise ValueError("No document chunks provided")

        if not (
            len(chunk_ids)
            == len(documents)
            == len(embeddings)
            == len(metadatas)
        ):
            raise ValueError(
                "Chunk IDs, documents, embeddings and metadata "
                "must have equal lengths"
            )

        self.collection.upsert(
            ids=chunk_ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        return len(chunk_ids)

    def search(
        self,
        query_embedding,
        top_k=5,
        category=None
    ):

        if not query_embedding:
            raise ValueError("Query embedding is empty")

        filters = None

        if category:
            filters = {
                "category": category
            }

        result = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=filters,
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        search_results = []

        ids = result.get("ids", [[]])[0]
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]

        for index in range(len(ids)):

            distance = distances[index]

            # Chroma cosine distance = 1 - cosine similarity.
            similarity = max(
                -1.0,
                min(1.0, 1.0 - distance)
            )

            search_results.append({
                "chunk_id": ids[index],
                "content": documents[index],
                "metadata": metadatas[index],
                "relevance_score": similarity
            })

        return search_results

    def count(self):

        return self.collection.count()
