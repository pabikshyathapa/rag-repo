
from functools import lru_cache

from sentence_transformers import SentenceTransformer


# Load the model only once and reuse it
@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """
    Load the Sentence Transformer embedding model.
    """
    return SentenceTransformer("all-MiniLM-L6-v2")


def embed_chunks(chunks: list[str]) -> list[list[float]]:
    """
    Convert text chunks into numerical embedding vectors.

    Args:
        chunks: List of text chunks.

    Returns:
        A list of embedding vectors.
    """

    if not chunks:
        return []

    model = get_embedding_model()

    embeddings = model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return embeddings.tolist()
