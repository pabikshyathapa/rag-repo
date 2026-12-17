
from sqlalchemy.orm import Session

from app.models.document import Document


def save_document_metadata(
    db: Session,
    document_id: str,
    filename: str,
    file_type: str,
    strategy: str,
    total_chunks: int,
    embedding_dimension: int,
    qdrant_collection: str
) -> Document:

    document = Document(
        document_id=document_id,
        filename=filename,
        file_type=file_type,
        chunking_strategy=strategy,
        total_chunks=total_chunks,
        embedding_dimension=embedding_dimension,
        qdrant_collection=qdrant_collection
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return document
def get_all_documents(db: Session) -> list[Document]:
    return db.query(Document).order_by(Document.id.desc()).all()