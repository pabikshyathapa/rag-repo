
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, File, HTTPException, UploadFile, Depends
from sqlalchemy.orm import Session
from app.services.retrieval_service import retrieve_relevant_chunks
from app.databases.database import get_db
from app.services.document_service import extract_text
from app.services.chunking_service import split_text
from app.services.embedding_service import embed_chunks
from app.services.qdrant_service import store_embeddings, get_vector_count
from app.services.metadata_service import (
    save_document_metadata,
    get_all_documents
)

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    strategy: Literal["fixed", "paragraph"] = "fixed",
    chunk_size: int = 500,
    overlap: int = 50,
    db: Session = Depends(get_db)
):
    """
    Upload a PDF or TXT document, extract text,
    split it into chunks, generate embeddings,
    store vectors in Qdrant and metadata in SQLite.
    """

    # 1. Check the file extension
    file_extension = Path(file.filename or "").suffix.lower()

    if file_extension not in [".pdf", ".txt"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported."
        )

    # 2. Validate chunk size
    if chunk_size <= 0:
        raise HTTPException(
            status_code=400,
            detail="Chunk size must be greater than zero."
        )

    # 3. Validate overlap
    if overlap < 0 or overlap >= chunk_size:
        raise HTTPException(
            status_code=400,
            detail="Overlap must be non-negative and smaller than chunk size."
        )

    # 4. Read the uploaded file
    file_content = await file.read()

    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    try:
        # 5. Extract text from the document
        extracted_text = extract_text(
            file_content,
            file_extension
        )

        if not extracted_text:
            raise HTTPException(
                status_code=400,
                detail="No readable text found in the document."
            )

        # 6. Split the extracted text into chunks
        chunks = split_text(
            text=extracted_text,
            strategy=strategy,
            chunk_size=chunk_size,
            overlap=overlap
        )

        # 7. Generate embeddings
        embeddings = embed_chunks(chunks)

        # 8. Store chunks and embeddings in Qdrant
        storage_result = store_embeddings(
            chunks=chunks,
            embeddings=embeddings,
            filename=file.filename or "unknown",
            file_type=file_extension,
            strategy=strategy
        )

        # 9. Save document metadata in SQLite
        metadata = save_document_metadata(
            db=db,
            document_id=storage_result["document_id"],
            filename=file.filename or "unknown",
            file_type=file_extension,
            strategy=strategy,
            total_chunks=len(chunks),
            embedding_dimension=len(embeddings[0]) if embeddings else 0,
            qdrant_collection=storage_result["collection_name"]
        )

        # 10. Return processing results
        return {
            "filename": file.filename,
            "file_type": file_extension,
            "chunking_strategy": strategy,
            "total_chunks": len(chunks),
            "total_embeddings": len(embeddings),
            "embedding_dimension": len(embeddings[0]) if embeddings else 0,
            "qdrant_collection": storage_result["collection_name"],
            "stored_vectors": storage_result["stored_vectors"],
            "document_id": storage_result["document_id"],
            "database_id": metadata.id,
            "metadata_saved": True,
            "message": (
                "Document uploaded, embedded, stored in Qdrant "
                "and saved in SQLite successfully."
            ),
            "chunks_preview": chunks[:3]
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not process the document: {str(error)}"
        )


# 11. Check the number of vectors stored in Qdrant
@router.get("/stats")
def get_document_stats():
    return {
        "qdrant_collection": "documents",
        "total_stored_vectors": get_vector_count()
    }
@router.get("/metadata")
def get_document_metadata(db: Session = Depends(get_db)):
    documents = get_all_documents(db)

    return [
        {
            "id": document.id,
            "document_id": document.document_id,
            "filename": document.filename,
            "file_type": document.file_type,
            "chunking_strategy": document.chunking_strategy,
            "total_chunks": document.total_chunks,
            "embedding_dimension": document.embedding_dimension,
            "qdrant_collection": document.qdrant_collection,
            "created_at": document.created_at.isoformat()
        }
        for document in documents
    ]
    
@router.get("/search")
def search_documents(
    question: str,
    limit: int = 5
):
    if not question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    if limit < 1 or limit > 20:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 20."
        )

    results = retrieve_relevant_chunks(
        question=question,
        limit=limit
    )

    return {
        "question": question,
        "total_results": len(results),
        "results": results
    }