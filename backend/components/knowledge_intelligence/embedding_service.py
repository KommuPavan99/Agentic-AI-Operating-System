
from sentence_transformers import SentenceTransformer


class EmbeddingService:

    def __init__(
        self,
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    ):

        self.model_name = model_name

        self.model = SentenceTransformer(
            self.model_name
        )

    def embed_documents(self, texts):

        if not texts:
            return []

        embeddings = self.model.encode(
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False
        )

        return embeddings.tolist()

    def embed_query(self, query: str):

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query cannot be empty")

        embedding = self.model.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False
        )

        return embedding[0].tolist()
