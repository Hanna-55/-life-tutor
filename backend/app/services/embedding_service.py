"""Embedding service using local sentence-transformers."""

from functools import lru_cache

from sentence_transformers import SentenceTransformer

from app.core.config import settings


@lru_cache(maxsize=1)
def _get_model() -> SentenceTransformer:
    """Lazy-load the embedding model once."""
    return SentenceTransformer(settings.embedding_model)


async def embed_text(text: str) -> list[float]:
    """Generate embedding vector for text."""
    model = _get_model()
    embedding = model.encode(text, normalize_embeddings=True)
    return embedding.tolist()
