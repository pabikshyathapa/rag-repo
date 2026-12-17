# PalmMind AI – RAG Backend

A backend application built with FastAPI for document ingestion and conversational Retrieval-Augmented Generation (RAG).

## Features

- Upload PDF and TXT documents.
- Extract and chunk document text using fixed-size and paragraph-based strategies.
- Generate embeddings using Sentence Transformers.
- Store vectors in Qdrant.
- Store document metadata and bookings in SQLite.
- Ask questions about uploaded documents using RAG.
- Maintain multi-turn conversation history using Redis.
- Collect and store interview booking details using an LLM.

## Technologies Used

- Python
- FastAPI
- Groq API
- Sentence Transformers
- Qdrant
- SQLite and SQLAlchemy
- Redis
- PyMuPDF

## Setup

1. Clone the repository:

```bash
git clone https://github.com/pabikshyathapa/rag-repo.git
cd rag-repo
```

2. Create and activate a virtual environment:

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a `.env` file using `.env.example` and add your Groq API key and Redis URL.

5. Start the application:

```bash
uvicorn app.main:app --reload
```

## API Documentation

After starting the application, visit:

`http://127.0.0.1:8000/docs`

## Run Tests

```bash
pytest
```

## Author

Pabikshya Thapa

GitHub: https://github.com/pabikshyathapa
