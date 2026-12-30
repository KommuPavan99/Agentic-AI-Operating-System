
class TextChunker:

    def __init__(self, chunk_size=500, chunk_overlap=100):

        if chunk_size <= 0:
            raise ValueError("Chunk size must be positive")

        if chunk_overlap < 0:
            raise ValueError("Chunk overlap cannot be negative")

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "Chunk overlap must be smaller than chunk size"
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_text(self, text: str):

        if not isinstance(text, str) or not text.strip():
            return []

        words = text.split()

        chunks = []

        start = 0

        while start < len(words):

            end = min(
                start + self.chunk_size,
                len(words)
            )

            chunk = " ".join(words[start:end])

            if chunk.strip():
                chunks.append(chunk)

            if end == len(words):
                break

            start = end - self.chunk_overlap

        return chunks

    def get_chunk_count(self, text: str):

        return len(self.split_text(text))
