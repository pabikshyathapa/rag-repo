# PalmMind AI – Document Ingestion & Conversational RAG Backend

A backend application built using **FastAPI** that supports document ingestion, text extraction, chunking, vector embeddings, semantic search, and conversational Retrieval-Augmented Generation (RAG). It also includes multi-turn chat memory and an AI-powered interview booking conversation.

## Features

### 1. Document Ingestion API
- Upload PDF and TXT documents.
- Extract text from uploaded documents.
- Supports two chunking strategies:
  - Fixed-size chunking
  - Paragraph-based chunking
- Generate vector embeddings using Sentence Transformers.
- Store document embeddings in Qdrant.
- Save document metadata in SQLite.

### 2. Conversational RAG API
- Ask questions about uploaded documents.
- Retrieve relevant document chunks using semantic search.
- Generate answers using the Groq LLM API.
- Maintain multi-turn conversation history using Redis.
- Return relevant document sources with answers.

### 3. Interview Booking
- Collect interview details through natural conversation.
- Extract name, email, date, and time using an LLM.
- Maintain incomplete booking details using Redis.
- Validate booking information.
- Store completed bookings in SQLite.

## Technologies Used

- **Backend:** Python, FastAPI
- **LLM:** Groq API
- **Embeddings:** Sentence Transformers (`all-MiniLM-L6-v2`)
- **Vector Database:** Qdrant
- **Relational Database:** SQLite, SQLAlchemy
- **Chat Memory:** Redis
- **Document Processing:** PyMuPDF
- **Testing:** Pytest

## Project Structure

```text
palmmind-rag-assignment/
│
├── app/
│   ├── api/
│   │   ├── bookings.py
│   │   ├── chat.py
│   │   └── documents.py
│   │
│   ├── core/
│   │   ├── llm_service.py
│   │   └── redis_service.py
│   │
│   ├── databases/
│   │   └── database.py
│   │
│   ├── models/
│   │   ├── booking.py
│   │   └── document.py
│   │
│   ├── schemas/
│   │   └── booking.py
│   │
│   ├── services/
│   │   ├── booking_conversation_service.py
│   │   ├── booking_service.py
│   │   ├── chat_memory_service.py
│   │   ├── chunking_service.py
│   │   ├── document_service.py
│   │   ├── embedding_service.py
│   │   ├── metadata_service.py
│   │   ├── qdrant_service.py
│   │   ├── rag_service.py
│   │   └── retrieval_service.py
│   │
│   └── main.py
│
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/pabikshyathapa/rag-repo.git
cd rag-repo
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

Add your own credentials:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
REDIS_URL=your_redis_url
```

Do not commit your `.env` file or expose your API keys.

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

The application will run at:

`http://127.0.0.1:8000`

## API Documentation

FastAPI provides interactive API documentation through Swagger UI:

`http://127.0.0.1:8000/docs`

### Main API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/documents/upload` | Upload and process PDF/TXT documents |
| GET | `/documents/stats` | Get document statistics |
| GET | `/documents/metadata` | Retrieve document metadata |
| GET | `/documents/search` | Search document chunks |
| POST | `/chat/ask` | Ask questions using RAG |
| POST | `/chat/book` | Start or continue interview booking |
| POST | `/bookings/` | Create a booking |
| GET | `/bookings/` | Retrieve bookings |

## Running Tests

Run the test suite using:

```bash
pytest
```

## Notes

- A valid Groq API key and Redis connection are required for the corresponding LLM and chat-memory features.
- Qdrant uses local persistent storage.
- SQLite is used for document metadata and interview booking records.
- The current PDF text extraction implementation does not perform OCR on scanned documents.

## Author

Pabikshya Thapa

GitHub: https://github.com/pabikshyathapa
