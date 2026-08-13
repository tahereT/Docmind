# DocMind - Enterprise AI Knowledge Assistant

DocMind is a production-oriented backend service that ingests PDF documents, extracts and chunks their contents, and prepares them for Retrieval-Augmented Generation (RAG) systems.

The goal of this project is not simply to build a PDF parser, but to build a clean, extensible backend architecture that can evolve into an enterprise AI knowledge assistant.

> **Current Sprint:** Sprint 3 – Retrieval-Augmented Generation
> **Status:** 🚧 In progress

---

# Features

- PDF upload REST API built with FastAPI
- PDF text extraction using PyMuPDF
- Custom recursive character chunking algorithm (without LangChain)
- Sentence embeddings using Sentence Transformers
- Semantic vector search with Qdrant
- Citation-aware search results (document, filename, page)
- Retrieval-Augmented Generation (RAG) answers with source citations
- Layered (Hexagonal-inspired) architecture
- Swappable interfaces for Extractor, Chunker, Embedder, and Vector Store
- Structured JSON logging with Structlog
- Request ID correlation middleware
- Docker Compose deployment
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
| Embeddings | Sentence Transformers (all-MiniLM-L6-v2) |
| Vector Database | Qdrant |
| LLM | Anthropic Claude |
| Logging | Structlog |
| Dependency Management | uv |
| Testing | Pytest |
| Containerization | Docker & Docker Compose |

---

# Architecture

DocMind follows a layered architecture inspired by **Hexagonal Architecture (Ports & Adapters)**.

The business logic is isolated from frameworks and infrastructure, making components independently testable and easily replaceable.

The application is organized into four layers:

- **Domain** contains pure business models (`Document`, `Page`, `Chunk`) with no framework dependencies.
- **Services** implement application logic through interfaces such as `Extractor`, `Chunker`, `Embedder`, and `VectorStore`.
- **Infrastructure** provides concrete implementations including `PyMuPDFExtractor`, `RecursiveCharacterChunker`, `SentenceTransformerEmbedder`, `QdrantVectorStore`, and `LocalStorage`.
- **API** exposes the application through FastAPI routers and coordinates requests using dependency injection.

Business workflows are encapsulated in dedicated services:

- **IngestionService** orchestrates document extraction, chunking, embedding generation, and vector storage.
- **SearchService** embeds user queries, performs semantic search against the vector database, and returns the most relevant chunks with citations.
- **RAGService** retrieves relevant chunks, builds a grounded prompt, and generates an answer with its source citations.

Because every major component is defined behind an interface, implementations can be replaced without changing the business logic. For example, another embedding model or vector database can be introduced by implementing the corresponding interface.

---

# Architecture Diagram

```mermaid
flowchart LR

    Client[Client]

    API[FastAPI API]

    Storage[LocalStorage]

    Ingestion[IngestionService]
    Search[SearchService]

    ExtractorI["Extractor"]
    ChunkerI["Chunker"]
    EmbedderI["Embedder"]
    StoreI["VectorStore"]

    PDF["PyMuPDFExtractor"]
    Chunker["RecursiveCharacterChunker"]
    Embedder["SentenceTransformerEmbedder"]
    Qdrant["QdrantVectorStore"]

    Domain["Document / Chunk"]

    Client --> API

    API --> Storage
    API --> Ingestion
    API --> Search

    Ingestion --> ExtractorI
    Ingestion --> ChunkerI
    Ingestion --> EmbedderI
    Ingestion --> StoreI

    Search --> EmbedderI
    Search --> StoreI

    ExtractorI --> PDF
    ChunkerI --> Chunker
    EmbedderI --> Embedder
    StoreI --> Qdrant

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

IngestionService->>Embedder: embed(chunks)
Embedder-->>IngestionService: Embeddings

IngestionService->>VectorStore: upsert(chunks, embeddings)
VectorStore-->>IngestionService: Stored

IngestionService-->>API: Document + Chunks

API-->>Client: Response DTO
```

---

# Search Flow 

```mermaid
sequenceDiagram

Client->>API: POST /api/v1/search

API->>SearchService: search(query)

SearchService->>Embedder: embed(query)
Embedder-->>SearchService: Query embedding

SearchService->>VectorStore: search(embedding)

VectorStore->>Qdrant: Similarity search
Qdrant-->>VectorStore: Top-k matches

VectorStore-->>SearchService: SearchResult list

SearchService-->>API: Search results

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
        ├── search_service.py
        ├── extraction/
        ├── chunking/
        ├── embedding/
        └── vector_store/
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

If you prefer running the application outside Docker, first start a Qdrant instance.

For example:

```bash
docker run -p 6333:6333 qdrant/qdrant
```

Then start the API:

```bash
uv run python main.py
```

The API will be available at

```
http://localhost:8000
```

---

# Running with Docker Compose

DocMind depends on **Qdrant** for vector storage. The easiest way to run the complete application is with Docker Compose.

Make sure you've copied `.env.example` to `.env` and configured the required environment variables, including:

- `QDRANT_URL`
- `QDRANT_COLLECTION_NAME`
- `EMBEDDING_MODEL`
- `ANTHROPIC_API_KEY`
- `GENERATION_MODEL`

Start all services:

```bash
docker compose up --build
```

The following services will be started:

- DocMind API
- Qdrant Vector Database

The API will be available at

```
http://localhost:8000
```

Qdrant will be available at

```
http://localhost:6333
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

## Search

```
POST /api/v1/search
```

Embeds the query, performs a semantic similarity search against Qdrant, and returns the most relevant chunks with citations (document, filename, page).

Example using curl

```bash
curl \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "page 2", "top_k": 2}' \
  http://localhost:8000/api/v1/search
```

Example response

```json
{
    "results": [
        {
            "document_id": "69d875a7-f654-4edb-becf-b0ee49c7fcc5",
            "filename": "sample.pdf",
            "page": 2,
            "text": "Hello from page 2\n",
            "score": 0.7411362
        },
        {
            "document_id": "69d875a7-f654-4edb-becf-b0ee49c7fcc5",
            "filename": "sample.pdf",
            "page": 3,
            "text": "Hello from page 3\n",
            "score": 0.6643567
        }
    ]
}
```

Results are ranked by similarity score, highest first. `top_k` defaults to 5 and must be at least 1; the query must be non-empty.

---

## Ask a Question (RAG)

```
POST /api/v1/ask
```

Retrieves the most relevant document chunks, asks the configured LLM to answer using only that context, and returns the answer with its sources.

Example using curl

```bash
curl \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"question": "What is covered on page 2?", "top_k": 2}' \
  http://localhost:8000/api/v1/ask
```

Example response

```json
{
    "answer": "Page 2 covers the requested topic [1].",
    "sources": [
        {
            "document_id": "69d875a7-f654-4edb-becf-b0ee49c7fcc5",
            "filename": "sample.pdf",
            "page": 2,
            "text": "Hello from page 2\\n",
            "score": 0.7411362
        }
    ]
}
```

`top_k` defaults to 5 and must be at least 1; `question` must be non-empty. If no relevant chunks are found, the endpoint returns a message explaining that no relevant information was found and an empty `sources` list. LLM authentication failures return `502`; provider rate limits return `429`.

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
    - Sentence embeddings
    - Qdrant vector store (upsert, search, payload integrity)
- Integration tests
    - Upload endpoint (success, invalid file type, corrupted PDF)
    - Search endpoint (relevance, `top_k` validation, empty collection, empty query)
    - Ask endpoint (RAG response, question validation, LLM error mapping)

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

## Sprint 2 — Semantic Search ✅

- Sentence embeddings
- Vector database integration (Qdrant)
- Semantic search API with citations
- Docker Compose multi-service deployment

## Sprint 3 — Retrieval-Augmented Generation 🚧

- RAG question-answering API (`POST /api/v1/ask`)
- Source citations
- Anthropic LLM integration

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
