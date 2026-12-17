
from app.services.embedding_service import embed_chunks
from app.services.qdrant_service import (
    get_qdrant_client,
    COLLECTION_NAME
)


def retrieve_relevant_chunks(
    question: str,
    limit: int = 5
) -> list[dict]:

    question_embedding = embed_chunks([question])[0]

    client = get_qdrant_client()

    # Retrieve extra candidates because some may be duplicates
    search_result = client.query_points(
        collection_name=COLLECTION_NAME,
        query=question_embedding,
        limit=limit * 10,
        with_payload=True
    )

    results = []
    seen_chunks = set()

    for point in search_result.points:
        payload = point.payload or {}

        chunk_text = payload.get("chunk_text", "")
        filename = payload.get("filename", "")

        # Identify duplicate chunks
        unique_key = (filename, chunk_text)

        if not chunk_text or unique_key in seen_chunks:
            continue

        seen_chunks.add(unique_key)

        results.append({
            "chunk_text": chunk_text,
            "filename": filename,
            "score": point.score
        })

        if len(results) >= limit:
            break

    return results
