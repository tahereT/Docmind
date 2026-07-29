from sentence_transformers import SentenceTransformer

from docmind.services.embedding.base import (
    Embedder,
    Embeddings,
)


class SentenceTransformerEmbedder(Embedder):
    """Embed text using a SentenceTransformer model."""

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    ) -> None:
        self.model = SentenceTransformer(model_name)

    def embed(
        self,
        texts: list[str],
    ) -> Embeddings:
        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )

        return embeddings.tolist()