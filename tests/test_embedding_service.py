
import pytest

from app.services.embedding_service import (
    embed_chunks,
    get_embedding_model
)


def test_embed_single_chunk():
    chunks = ["This is a test document."]

    embeddings = embed_chunks(chunks)

    assert len(embeddings) == 1
    assert len(embeddings[0]) == 384


def test_embed_multiple_chunks():
    chunks = [
        "This is the first document.",
        "This is the second document.",
        "This is the third document."
    ]

    embeddings = embed_chunks(chunks)

    assert len(embeddings) == 3
    assert all(len(vector) == 384 for vector in embeddings)


def test_embeddings_are_normalized():
    chunks = ["Testing normalized embeddings."]

    embeddings = embed_chunks(chunks)
    vector = embeddings[0]

    magnitude = sum(value ** 2 for value in vector) ** 0.5

    assert magnitude == pytest.approx(1.0, abs=0.001)


def test_empty_chunks():
    embeddings = embed_chunks([])

    assert embeddings == []


def test_embedding_model_is_cached():
    first_model = get_embedding_model()
    second_model = get_embedding_model()

    assert first_model is second_model
