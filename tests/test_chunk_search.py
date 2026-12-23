from app.models import Document, DocumentChunk


def test_chunk_search_finds_matching_chunk(client, db):
    document = Document(
        title="Database Fundamentals",
        subject="DBMS",
    )
    db.add(document)
    db.flush()

    chunk = DocumentChunk(
        document_id=document.id,
        chunk_index=2,
        page_number=5,
        content="Database management systems organize and manage stored information.",
    )
    db.add(chunk)
    db.commit()

    response = client.get(
        "/chunks/search",
        params={"q": "database management"},
    )

    assert response.status_code == 200

    results = response.json()
    assert len(results) == 1
    assert results[0]["chunk_id"] == chunk.id
    assert results[0]["document_id"] == document.id
    assert results[0]["document_title"] == "Database Fundamentals"
    assert results[0]["page_number"] == 5
    assert results[0]["chunk_index"] == 2
    assert results[0]["content"] == chunk.content
    assert results[0]["score"] > 0


def test_chunk_search_orders_results_by_relevance(client, db):
    document = Document(
        title="DBMS Notes",
        subject="DBMS",
    )
    db.add(document)
    db.flush()

    less_relevant = DocumentChunk(
        document_id=document.id,
        chunk_index=0,
        page_number=1,
        content="Database management is important.",
    )
    more_relevant = DocumentChunk(
        document_id=document.id,
        chunk_index=1,
        page_number=2,
        content=(
            "Database management improves database management. "
            "Database management is important."
        ),
    )

    db.add_all([less_relevant, more_relevant])
    db.commit()

    response = client.get(
        "/chunks/search",
        params={"q": "database management"},
    )

    assert response.status_code == 200

    results = response.json()
    assert len(results) == 2
    assert results[0]["chunk_id"] == more_relevant.id
    assert results[1]["chunk_id"] == less_relevant.id
    assert results[0]["score"] >= results[1]["score"]


def test_chunk_search_filters_by_document_id(client, db):
    doc_one = Document(title="Doc One", subject="DBMS")
    doc_two = Document(title="Doc Two", subject="OS")
    db.add_all([doc_one, doc_two])
    db.flush()

    chunk_one = DocumentChunk(
        document_id=doc_one.id,
        chunk_index=0,
        page_number=1,
        content="Indexing speeds up database queries.",
    )
    chunk_two = DocumentChunk(
        document_id=doc_two.id,
        chunk_index=0,
        page_number=1,
        content="Indexing speeds up file system lookups.",
    )
    db.add_all([chunk_one, chunk_two])
    db.commit()

    response = client.get(
        "/chunks/search",
        params={"q": "indexing", "document_id": doc_one.id},
    )

    assert response.status_code == 200

    results = response.json()
    assert len(results) == 1
    assert results[0]["chunk_id"] == chunk_one.id
    assert results[0]["document_id"] == doc_one.id
    assert results[0]["document_title"] == "Doc One"


def test_chunk_search_returns_empty_list_when_no_match(client, db):
    response = client.get(
        "/chunks/search",
        params={"q": "quantum banana xyz"},
    )

    assert response.status_code == 200
    assert response.json() == []


def test_chunk_search_validates_query_parameter(client, db):
    missing = client.get("/chunks/search")
    assert missing.status_code == 422

    empty = client.get("/chunks/search", params={"q": ""})
    assert empty.status_code == 422

    whitespace = client.get("/chunks/search", params={"q": "   "})
    assert whitespace.status_code == 422
    assert whitespace.json()["detail"] == (
        "Search query cannot be empty or whitespace."
    )


def test_chunk_search_applies_and_validates_limit(client, db):
    document = Document(title="Limit Test", subject="DBMS")
    db.add(document)
    db.flush()

    chunks = [
        DocumentChunk(
            document_id=document.id,
            chunk_index=i,
            page_number=i + 1,
            content=f"PostgreSQL indexing concept number {i}.",
        )
        for i in range(3)
    ]
    db.add_all(chunks)
    db.commit()

    response = client.get(
        "/chunks/search",
        params={"q": "postgresql indexing", "limit": 2},
    )
    assert response.status_code == 200
    assert len(response.json()) == 2

    too_low = client.get(
        "/chunks/search",
        params={"q": "postgresql indexing", "limit": 0},
    )
    assert too_low.status_code == 422

    too_high = client.get(
        "/chunks/search",
        params={"q": "postgresql indexing", "limit": 51},
    )
    assert too_high.status_code == 422
