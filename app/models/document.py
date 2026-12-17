
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String

from app.databases.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)

    document_id = Column(String, unique=True, index=True, nullable=False)

    filename = Column(String, nullable=False)

    file_type = Column(String, nullable=False)

    chunking_strategy = Column(String, nullable=False)

    total_chunks = Column(Integer, nullable=False)

    embedding_dimension = Column(Integer, nullable=False)

    qdrant_collection = Column(String, nullable=False)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
