
from unittest.mock import patch

from app.services.rag_service import answer_question


@patch("app.services.rag_service.generate_answer")
@patch("app.services.rag_service.retrieve_relevant_chunks")
def test_answer_question_success(mock_retrieve, mock_generate):
    mock_retrieve.return_value = [
        {
            "chunk_text": "Figma is a UI design tool.",
            "filename": "test.pdf",
            "score": 0.95
        }
    ]

    mock_generate.return_value = "Figma is used for UI design."

    result = answer_question(
        question="What is Figma?"
    )

    assert result["question"] == "What is Figma?"
    assert result["answer"] == "Figma is used for UI design."
    assert len(result["sources"]) == 1
    assert result["sources"][0]["filename"] == "test.pdf"
    mock_generate.assert_called_once()


@patch("app.services.rag_service.generate_answer")
@patch("app.services.rag_service.retrieve_relevant_chunks")
def test_answer_question_no_relevant_chunks(
    mock_retrieve,
    mock_generate
):
    mock_retrieve.return_value = []

    result = answer_question(
        question="What is Figma?"
    )

    assert result["answer"] == (
        "I could not find relevant information in the uploaded documents."
    )
    assert result["sources"] == []
    mock_generate.assert_not_called()


@patch("app.services.rag_service.generate_answer")
@patch("app.services.rag_service.retrieve_relevant_chunks")
def test_answer_question_passes_history(
    mock_retrieve,
    mock_generate
):
    mock_retrieve.return_value = [
        {
            "chunk_text": "Figma is a UI design tool.",
            "filename": "test.pdf",
            "score": 0.95
        }
    ]

    mock_generate.return_value = "It is used for UI design."

    history = [
        {"role": "user", "content": "Tell me about Figma."},
        {"role": "assistant", "content": "Figma is a design tool."}
    ]

    answer_question(
        question="What is it used for?",
        history=history
    )

    mock_generate.assert_called_once_with(
        context="Figma is a UI design tool.",
        question="What is it used for?",
        history=history
    )


@patch("app.services.rag_service.generate_answer")
@patch("app.services.rag_service.retrieve_relevant_chunks")
def test_answer_question_passes_limit(
    mock_retrieve,
    mock_generate
):
    mock_retrieve.return_value = [
        {
            "chunk_text": "Python is a programming language.",
            "filename": "python.txt",
            "score": 0.90
        }
    ]

    mock_generate.return_value = "Python is a programming language."

    answer_question(
        question="What is Python?",
        limit=3
    )

    mock_retrieve.assert_called_once_with(
        question="What is Python?",
        limit=3
    )
