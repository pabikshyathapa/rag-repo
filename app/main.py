
from fastapi import FastAPI

from app.api.documents import router as documents_router
from app.databases.database import Base, engine
from app.models.document import Document
from app.models.booking import Booking
from app.api.chat import router as chat_router
from app.api.bookings import router as bookings_router

app = FastAPI(
    title="Palm Mind AI - RAG Backend",
    description="A document-based conversational AI backend with RAG.",
    version="1.0.0"
)


# Create database tables
Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {
        "message": "Welcome to Palm Mind AI RAG Backend!",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Backend is working properly"
    }


# Register document upload endpoints
app.include_router(documents_router)
app.include_router(chat_router)
app.include_router(bookings_router)
