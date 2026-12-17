
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.databases.database import Base
from app.services.metadata_service import (
    save_document_metadata,
    get_all_documents
)


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_save_document_metadata(db_session):
    document = save_document_metadata(
        db=db_session,
        document_id="test-document-001",
        filename="test.pdf",
        file_type=".pdf",
        strategy="fixed",
        total_chunks=5,
        embedding_dimension=384,
        qdrant_collection="documents"
    )

    assert document.id is not None
    assert document.filename == "test.pdf"
    assert document.total_chunks == 5
    assert document.embedding_dimension == 384


def test_get_all_documents(db_session):
    save_document_metadata(
        db=db_session,
        document_id="doc-001",
        filename="first.pdf",
        file_type=".pdf",
        strategy="fixed",
        total_chunks=3,
        embedding_dimension=384,
        qdrant_collection="documents"
    )

    save_document_metadata(
        db=db_session,
        document_id="doc-002",
        filename="second.txt",
        file_type=".txt",
        strategy="paragraph",
        total_chunks=4,
        embedding_dimension=384,
        qdrant_collection="documents"
    )

    documents = get_all_documents(db_session)

    assert len(documents) == 2
    assert documents[0].filename == "second.txt"
    assert documents[1].filename == "first.pdf"


def test_get_all_documents_when_empty(db_session):
    documents = get_all_documents(db_session)

    assert documents == []
