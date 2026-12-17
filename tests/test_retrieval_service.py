
import pytest
from qdrant_client import QdrantClient, models

from app.services import retrieval_service


@pytest.fixture
def mock_qdrant(tmp_path, monkeypatch):
    client = QdrantClient(path=str(tmp_path / "qdrant_test"))

    client.create_collection(
        collection_name="documents",
        vectors_config=models.VectorParams(
            size=384,
            distance=models.Distance.COSINE
        )
    )

    monkeypatch.setattr(
        retrieval_service,
        "get_qdrant_client",
        lambda: client
    )

    monkeypatch.setattr(
        retrieval_service,
        "embed_chunks",
        lambda chunks: [[0.1] * 384 for _ in chunks]
    )

    yield client
    client.close()


def add_test_points(client, chunks):
    points = []

    for index, (filename, chunk_text) in enumerate(chunks):
        points.append(
            models.PointStruct(
                id=index + 1,
                vector=[0.1] * 384,
                payload={
                    "filename": filename,
                    "chunk_text": chunk_text
                }
            )
        )

    client.upsert(
        collection_name="documents",
        points=points,
        wait=True
    )


def test_retrieve_relevant_chunks(mock_qdrant):
    add_test_points(mock_qdrant, [
        ("test.pdf", "Figma is a UI design tool."),
        ("test.pdf", "Python is a programming language.")
    ])

    results = retrieval_service.retrieve_relevant_chunks(
        question="What is Figma?",
        limit=2
    )

    assert len(results) == 2
    assert all("chunk_text" in item for item in results)
    assert all("filename" in item for item in results)
    assert all("score" in item for item in results)


def test_retrieve_removes_duplicate_chunks(mock_qdrant):
    add_test_points(mock_qdrant, [
        ("test.pdf", "Figma is a design tool."),
        ("test.pdf", "Figma is a design tool."),
        ("test.pdf", "Python is a programming language.")
    ])

    results = retrieval_service.retrieve_relevant_chunks(
        question="Tell me about design",
        limit=5
    )

    assert len(results) == 2


def test_retrieve_respects_limit(mock_qdrant):
    add_test_points(mock_qdrant, [
        ("one.pdf", "First chunk"),
        ("two.pdf", "Second chunk"),
        ("three.pdf", "Third chunk")
    ])

    results = retrieval_service.retrieve_relevant_chunks(
        question="Find documents",
        limit=2
    )

    assert len(results) == 2


def test_retrieve_returns_empty_list(mock_qdrant):
    results = retrieval_service.retrieve_relevant_chunks(
        question="What is Figma?",
        limit=5
    )

    assert results == []


def test_retrieve_same_text_from_different_files(mock_qdrant):
    add_test_points(mock_qdrant, [
        ("first.pdf", "Figma is a design tool."),
        ("second.pdf", "Figma is a design tool.")
    ])

    results = retrieval_service.retrieve_relevant_chunks(
        question="What is Figma?",
        limit=5
    )

    assert len(results) == 2
