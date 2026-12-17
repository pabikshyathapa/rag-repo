
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.databases.database import get_db
from sqlalchemy.orm import Session
from fastapi import Depends

from app.services.booking_conversation_service import (
    process_booking_message
)
from app.services.chat_memory_service import save_message
from app.services.rag_service import answer_question
from app.services.chat_memory_service import (
    get_chat_history,
    save_message
)


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="Question about the uploaded documents"
    )

    limit: int = Field(
        default=5,
        ge=1,
        le=20
    )

    session_id: str | None = Field(
        default=None,
        description="Reuse this ID to continue a conversation"
    )


@router.post("/ask")
def chat_with_documents(request: ChatRequest):
    try:
        # Create a new session or reuse an existing one
        session_id = request.session_id or str(uuid4())

        # Retrieve previous conversation
        history = get_chat_history(session_id)

        # Generate an answer using RAG and conversation history
        result = answer_question(
            question=request.question,
            limit=request.limit,
            history=history
        )

        # Save the current conversation in Redis
        save_message(
            session_id,
            "user",
            request.question
        )

        save_message(
            session_id,
            "assistant",
            result["answer"]
        )

        # Include session ID in the response
        result["session_id"] = session_id

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not generate an answer: {str(error)}"
        )


@router.post("/book")
def book_interview_conversation(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    try:
        # Create or reuse the conversation session
        session_id = request.session_id or str(uuid4())

        # Process the booking message
        result = process_booking_message(
            db=db,
            session_id=session_id,
            message=request.question
        )

        # Save the conversation in Redis
        save_message(
            session_id,
            "user",
            request.question
        )

        save_message(
            session_id,
            "assistant",
            result["message"]
        )

        # Return the result and session ID
        result["session_id"] = session_id

        return result

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Could not process booking: {str(error)}"
        )
