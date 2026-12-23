# KnowBase — Architecture

A local Python knowledge-base and RAG backend built with **FastAPI**, **PostgreSQL**, **SQLAlchemy**, and **Alembic**. It ingests PDFs, breaks them into text chunks, stores them in Postgres, and serves search queries.

## High-Level Data Flow

```mermaid
flowchart LR
    subgraph Ingestion ["1. Ingestion Flow"]
        A[Upload PDF] --> B[pypdf Text Extraction]
        B --> C[Character-Based Chunking]
        C --> D[(PostgreSQL)]
    end

    subgraph Retrieval ["2. Search Flow"]
        E["GET /documents/search?q=..."] --> F[FastAPI Route]
        F --> G[Relevance / Full-Text Search]
        G --> D
        D --> H[Return Matching Chunks]
    end
