
from typing import Literal


ChunkingStrategy = Literal["fixed", "paragraph"]


def fixed_size_chunking(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50
) -> list[str]:
    """
    Split text into fixed-size chunks with overlapping characters.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be non-negative and smaller than chunk size.")

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def paragraph_chunking(
    text: str,
    chunk_size: int = 500
) -> list[str]:
    """
    Group paragraphs into chunks without breaking paragraph boundaries,
    except when an individual paragraph is longer than chunk_size.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    paragraphs = [
        paragraph.strip()
        for paragraph in text.split("\n\n")
        if paragraph.strip()
    ]

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:

        # Handle paragraphs that are longer than the chunk size
        if len(paragraph) > chunk_size:

            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            chunks.extend(
                fixed_size_chunking(paragraph, chunk_size, 0)
            )
            continue

        # Add the paragraph to the current chunk if it fits
        if not current_chunk:
            current_chunk = paragraph

        elif len(current_chunk) + len(paragraph) + 2 <= chunk_size:
            current_chunk += "\n\n" + paragraph

        else:
            chunks.append(current_chunk)
            current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def split_text(
    text: str,
    strategy: ChunkingStrategy = "fixed",
    chunk_size: int = 500,
    overlap: int = 50
) -> list[str]:
    """
    Select and execute the requested chunking strategy.
    """

    if not text.strip():
        return []

    if strategy == "fixed":
        return fixed_size_chunking(text, chunk_size, overlap)

    elif strategy == "paragraph":
        return paragraph_chunking(text, chunk_size)

    raise ValueError("Unsupported chunking strategy.")
