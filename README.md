# DocMind - Enterprise AI Knowledge Assistant

DocMind is a production-oriented backend service that ingests PDF documents, extracts and chunks their contents, and prepares them for Retrieval-Augmented Generation (RAG) systems.

The goal of this project is not simply to build a PDF parser, but to build a clean, extensible backend architecture that can evolve into an enterprise AI knowledge assistant.

> **Current Sprint:** Sprint 1 – Document Ingestion Pipeline  
> **Status:** ✅ Complete

---

# Features

- PDF upload REST API built with FastAPI
- PDF text extraction using PyMuPDF
- Custom recursive character chunking algorithm (without LangChain)
- Layered (Hexagonal-inspired) architecture
- Structured JSON logging with Structlog
- Request ID correlation middleware
- Dockerized application
- Unit and integration tests with Pytest
- Auto-generated OpenAPI / Swagger documentation

---

# Tech Stack

| Category | Technology |
|-----------|------------|
| Language | Python 3.12 |
| API | FastAPI |
| Validation | Pydantic |
| PDF Processing | PyMuPDF |
| Logging | Structlog |
| Dependency Management | uv |
| Testing | Pytest |
| Containerization | Docker |

---

# Architecture

DocMind follows a layered architecture inspired by **Hexagonal Architecture (Ports & Adapters)**.

The business logic is isolated from frameworks and infrastructure.

- **Domain** contains pure business models.
- **Services** implement application logic using interfaces.
- **Infrastructure** provides concrete implementations.
- **API** exposes the application over HTTP.

This separation makes components independently testable and easily replaceable.

For example:

- `Extractor` is an interface.
- `PyMuPDFExtractor` is one implementation.
- Another extractor (OCR, Word, HTML, etc.) can be added without changing business logic.

---

# Architecture Diagram

```mermaid
flowchart LR

    Client[Client]

    API[FastAPI Router]

    Storage[LocalStorage]

    Service[IngestionService]

    ExtractorI["Extractor Interface"]

    ChunkerI["Chunker Interface"]

    PDF["PyMuPDFExtractor"]

    Chunker["RecursiveCharacterChunker"]

    Domain["Document / Chunk"]

    Client --> API

    API --> Storage

    API --> Service

    Service --> ExtractorI
    Service --> ChunkerI

    ExtractorI --> PDF
    ChunkerI --> Chunker

    PDF --> Domain
    Chunker --> Domain
```

---

# Upload Request Flow

```mermaid
sequenceDiagram

Client->>API: POST /api/v1/documents

API->>LocalStorage: Save uploaded file

LocalStorage-->>API: File path

API->>IngestionService: ingest()

IngestionService->>Extractor: extract()

Extractor-->>IngestionService: Document

IngestionService->>Chunker: chunk()

Chunker-->>IngestionService: Chunks

IngestionService-->>API: Document + Chunks

API-->>Client: JSON response
```

---

# Project Structure

```
src/
└── docmind/
    ├── api/
    │   ├── schemas/
    │   └── v1/
    │       └── routers/
    ├── core/
    ├── domain/
    ├── infrastructure/
    │   └── storage/
    └── services/
        ├── ingestion_service.py
        ├── extraction/
        └── chunking/
```

---

# Quick Start

## Clone the repository

```bash
git clone <repository-url>

cd docmind
```

## Install dependencies

```bash
uv sync
```

## Configure environment

Copy the example environment file.

```bash
cp .env.example .env
```

Edit the values if necessary.

---

## Run locally

```bash
uv run python main.py
```

The API will be available at

```
http://localhost:8000
```

---

# Running with Docker

Build the image

```bash
docker build -t docmind .
```

Run the container

```bash
docker run \
    -p 8000:8000 \
    --env-file .env \
    docmind
```

---

# API

## Health Check

```
GET /api/v1/health
```

Response

```json
{
    "status": "ok"
}
```

---

## Upload Document

```
POST /api/v1/documents
```

Example using curl

```bash
curl \
  -X POST \
  -F "file=@tests/fixtures/sample.pdf" \
  http://localhost:8000/api/v1/documents
```

Example response

```json
{
    "document_id": "4b42b7f8-c75c-43d6-a2f4-3fd65f4a0a2b",
    "filename": "sample.pdf",
    "page_count": 3,
    "chunk_count": 3,
    "preview": "Hello from page 1\n"
}
```

---

# API Documentation

FastAPI automatically generates interactive API documentation.

After starting the application, visit

```
http://localhost:8000/docs
```

for Swagger UI.

OpenAPI schema is also available at

```
http://localhost:8000/openapi.json
```

---

# Testing

Run all tests

```bash
uv run pytest
```

Run only unit tests

```bash
uv run pytest tests/unit
```

Run only integration tests

```bash
uv run pytest tests/integration
```

Current test suite includes

- Unit tests
    - PDF extraction
    - Recursive chunking
    - Validation
- Integration tests
    - Upload endpoint
    - Success path
    - Invalid file type
    - Corrupted PDF

---

# Logging

DocMind uses **Structlog** to produce structured JSON logs.

Each incoming request is assigned a unique Request ID, allowing all log messages generated during the request to be correlated.

Example

```json
{
  "request_id": "1bc28c83-f744-43af-87d6-f0bc0d8f9f18",
  "event": "upload_received",
  "filename": "sample.pdf"
}
```

---

# Why Not LangChain?

The document chunking algorithm is implemented from scratch instead of using LangChain's built-in text splitter.

This decision was intentional.

Writing the recursive chunking algorithm demonstrates understanding of the underlying algorithm and keeps the project independent from framework-specific implementations.

---

# Roadmap

## Sprint 1 — Document Ingestion ✅

- PDF upload API
- Text extraction
- Recursive chunking
- Docker support
- Structured logging
- Testing

## Sprint 2

- Sentence embeddings
- Vector database integration
- Similarity search

## Sprint 3

- Retrieval-Augmented Generation (RAG)
- Source citations
- LLM integration

## Sprint 4

- Multi-document chat
- Streaming responses
- Authentication
- Production deployment

---

# Why This Project?

Many RAG tutorials focus on connecting existing libraries together.

DocMind takes a different approach.

The project is designed to resemble a production backend, emphasizing clean architecture, dependency inversion, testing, structured logging, containerization, and extensibility.

The long-term goal is to evolve DocMind into a complete enterprise-ready AI knowledge platform while demonstrating engineering practices expected of Machine Learning and AI Engineers.