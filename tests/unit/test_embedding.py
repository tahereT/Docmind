from numpy import dot
from numpy.linalg import norm

from docmind.services.embedding.sentence_transformer import (
    SentenceTransformerEmbedder,
)


def cosine_similarity(a, b):
    return dot(a, b) / (norm(a) * norm(b))


def test_similar_sentences_are_closer() -> None:
    embedder = SentenceTransformerEmbedder()

    embeddings = embedder.embed(
        [
            "The cat is sleeping on the sofa.",
            "A kitten is resting on the couch.",
            "The stock market fell sharply today.",
        ]
    )

    cat_similarity = cosine_similarity(
        embeddings[0],
        embeddings[1],
    )

    finance_similarity = cosine_similarity(
        embeddings[0],
        embeddings[2],
    )

    assert cat_similarity > finance_similarity

def test_embedding_dimension() -> None:
    embedder = SentenceTransformerEmbedder()

    embedding = embedder.embed(["Hello world"])[0]

    assert len(embedding) == 384