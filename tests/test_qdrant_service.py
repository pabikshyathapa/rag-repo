
import pytest
from qdrant_client import QdrantClient

from app.services import qdrant_service


@pytest.fixture
def temporary_qdrant(tmp_path, monkeypatch):
    client = QdrantClient(
        path=str(tmp_path / "qdrant_test")
    )

    monkeypatch.setattr(
        qdrant_service,
        "get_qdrant_client",
        lambda: client
    )

    yield client

    client.close()


def test_store_embeddings(temporary_qdrant):
    chunks = [
        "This is the first test chunk.",
        "This is the second test chunk."
    ]

    embeddings = [
        [0.1] * 384,
        [0.2] * 384
    ]

    result = qdrant_service.store_embeddings(
        chunks=chunks,
        embeddings=embeddings,
        filename="test.pdf",
        file_type=".pdf",
        strategy="fixed"
    )

    assert result["stored_vectors"] == 2
    assert result["collection_name"] == "documents"
    assert result["document_id"] is not None


def test_store_embeddings_payload(temporary_qdrant):
    chunks = ["Testing Qdrant payload storage."]
    embeddings = [[0.1] * 384]

    qdrant_service.store_embeddings(
        chunks=chunks,
        embeddings=embeddings,
        filename="test.txt",
        file_type=".txt",
        strategy="paragraph"
    )

    points, _ = temporary_qdrant.scroll(
        collection_name="documents",
        limit=10,
        with_payload=True,
        with_vectors=False
    )

    assert len(points) == 1
    assert points[0].payload["filename"] == "test.txt"
    assert points[0].payload["chunk_text"] == chunks[0]
    assert points[0].payload["chunk_index"] == 0


def test_store_embeddings_mismatched_lengths():
    chunks = ["First chunk", "Second chunk"]
    embeddings = [[0.1] * 384]

    with pytest.raises(ValueError):
        qdrant_service.store_embeddings(
            chunks=chunks,
            embeddings=embeddings,
            filename="test.pdf",
            file_type=".pdf",
            strategy="fixed"
        )


def test_store_empty_embeddings():
    with pytest.raises(ValueError):
        qdrant_service.store_embeddings(
            chunks=[],
            embeddings=[],
            filename="test.pdf",
            file_type=".pdf",
            strategy="fixed"
        )


def test_get_vector_count(temporary_qdrant):
    chunks = ["First chunk", "Second chunk"]
    embeddings = [
        [0.1] * 384,
        [0.2] * 384
    ]

    qdrant_service.store_embeddings(
        chunks=chunks,
        embeddings=embeddings,
        filename="test.pdf",
        file_type=".pdf",
        strategy="fixed"
    )

    count = qdrant_service.get_vector_count()

    assert count == 2


def test_create_collection_multiple_times(temporary_qdrant):
    qdrant_service.create_collection()
    qdrant_service.create_collection()

    assert temporary_qdrant.collection_exists("documents")
