
import pytest

from app.services.chunking_service import (
    fixed_size_chunking,
    paragraph_chunking,
    split_text
)


def test_fixed_size_chunking():
    text = "A" * 1000

    chunks = fixed_size_chunking(
        text,
        chunk_size=500,
        overlap=50
    )

    assert len(chunks) == 3
    assert all(len(chunk) <= 500 for chunk in chunks)


def test_fixed_chunking_invalid_size():
    with pytest.raises(ValueError):
        fixed_size_chunking("Hello world", chunk_size=0)


def test_fixed_chunking_invalid_overlap():
    with pytest.raises(ValueError):
        fixed_size_chunking("Hello world", chunk_size=100, overlap=100)


def test_paragraph_chunking():
    text = "First paragraph.\n\nSecond paragraph.\n\nThird paragraph."

    chunks = paragraph_chunking(text, chunk_size=30)

    assert len(chunks) == 3
    assert "First paragraph." in chunks[0]
    assert "Second paragraph." in chunks[1]
    assert "Third paragraph." in chunks[2]


def test_long_paragraph_splitting():
    text = "A" * 250

    chunks = paragraph_chunking(text, chunk_size=100)

    assert len(chunks) == 3
    assert all(len(chunk) <= 100 for chunk in chunks)


def test_split_text_empty_input():
    assert split_text("   ") == []


def test_split_text_fixed_strategy():
    text = "A" * 1000

    chunks = split_text(
        text,
        strategy="fixed",
        chunk_size=500,
        overlap=50
    )

    assert len(chunks) == 3


def test_split_text_paragraph_strategy():
    text = "First paragraph.\n\nSecond paragraph."

    chunks = split_text(
        text,
        strategy="paragraph",
        chunk_size=500
    )

    assert len(chunks) == 1


def test_unsupported_strategy():
    with pytest.raises(ValueError):
        split_text("Hello world", strategy="invalid")
