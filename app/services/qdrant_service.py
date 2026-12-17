
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

from qdrant_client import QdrantClient, models


# Collection configuration
COLLECTION_NAME = "documents"
VECTOR_SIZE = 384


@lru_cache(maxsize=1)
def get_qdrant_client() -> QdrantClient:
    """
    Create and reuse a local persistent Qdrant client.
    """

    storage_path = Path("qdrant_data")
    storage_path.mkdir(exist_ok=True)

    return QdrantClient(path=str(storage_path))


def create_collection() -> None:
    """
    Create the documents collection if it does not exist.
    """

    client = get_qdrant_client()

    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=models.Distance.COSINE
            )
        )


def store_embeddings(
    chunks: list[str],
    embeddings: list[list[float]],
    filename: str,
    file_type: str,
    strategy: str
) -> dict:
    """
    Store document chunks and their embedding vectors in Qdrant.
    """

    if len(chunks) != len(embeddings):
        raise ValueError(
            "The number of chunks and embeddings must match."
        )

    if not chunks:
        raise ValueError("No chunks available to store.")

    create_collection()

    client = get_qdrant_client()

    document_id = str(uuid4())

    points = []

    for index, (chunk, embedding) in enumerate(
        zip(chunks, embeddings)
    ):
        points.append(
            models.PointStruct(
                id=str(uuid4()),
                vector=embedding,
                payload={
                    "document_id": document_id,
                    "filename": filename,
                    "file_type": file_type,
                    "chunk_index": index,
                    "chunk_text": chunk,
                    "chunking_strategy": strategy
                }
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True
    )

    return {
        "document_id": document_id,
        "collection_name": COLLECTION_NAME,
        "stored_vectors": len(points)
    }

def get_vector_count() -> int:
    create_collection()

    client = get_qdrant_client()

    result = client.count(
        collection_name=COLLECTION_NAME,
        exact=True
    )

    return result.count
