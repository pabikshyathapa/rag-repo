
from app.services.retrieval_service import retrieve_relevant_chunks
from app.core.llm_service import generate_answer


def answer_question(
    question: str,
    limit: int = 5,
    history: list[dict[str, str]] | None = None
) -> dict:

    retrieved_chunks = retrieve_relevant_chunks(
        question=question,
        limit=limit
    )

    if not retrieved_chunks:
        return {
            "question": question,
            "answer": "I could not find relevant information in the uploaded documents.",
            "sources": []
        }

    context = "\n\n".join(
        result["chunk_text"]
        for result in retrieved_chunks
    )

    answer = generate_answer(
        context=context,
        question=question,
        history=history
    )

    return {
        "question": question,
        "answer": answer,
        "sources": [
            {
                "filename": result["filename"],
                "score": result["score"]
            }
            for result in retrieved_chunks
        ]
    }
