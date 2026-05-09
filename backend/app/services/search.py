"""
Search service — fulltext (MongoDB text index) and semantic (ChromaDB + LLM query expansion).

See SEARCH_SPEC.md for query decomposition prompts and ranking details.
"""
from datetime import datetime
from typing import Optional

from bson import ObjectId

from app.db.mongo import get_db
from app.models.document import DocumentSummary, SearchResponse


async def search(
    q: str,
    mode: str = "fulltext",
    category: Optional[str] = None,
    tags: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    limit: int = 20,
    offset: int = 0,
) -> SearchResponse:
    limit = min(limit, 100)

    if mode == "semantic":
        return await _semantic_search(q, category, tags, date_from, date_to, limit, offset)
    return await _fulltext_search(q, category, tags, date_from, date_to, limit, offset)


async def _fulltext_search(
    q: str,
    category: Optional[str],
    tags: Optional[str],
    date_from: Optional[str],
    date_to: Optional[str],
    limit: int,
    offset: int,
) -> SearchResponse:
    db = get_db()
    col = db["documents"]

    mongo_filter: dict = {"$text": {"$search": q}, "processing_status": "done"}
    _apply_filters(mongo_filter, category, tags, date_from, date_to)

    cursor = col.find(mongo_filter, {"score": {"$meta": "textScore"}})
    cursor = cursor.sort([("score", {"$meta": "textScore"})]).skip(offset).limit(limit)

    docs = await cursor.to_list(length=limit)
    total = await col.count_documents(mongo_filter)

    return SearchResponse(
        results=[_to_summary(d) for d in docs],
        total=total,
        query_expansions=[],
    )


async def _semantic_search(
    q: str,
    category: Optional[str],
    tags: Optional[str],
    date_from: Optional[str],
    date_to: Optional[str],
    limit: int,
    offset: int,
) -> SearchResponse:
    # TODO: implement query decomposition via LLMClient + ChromaDB nearest-neighbour lookup
    # See SEARCH_SPEC.md for the full algorithm.
    raise NotImplementedError("Semantic search not yet implemented. See SEARCH_SPEC.md.")


def _apply_filters(
    mongo_filter: dict,
    category: Optional[str],
    tags: Optional[str],
    date_from: Optional[str],
    date_to: Optional[str],
) -> None:
    if category:
        mongo_filter["category"] = category
    if tags:
        tag_list = [t.strip() for t in tags.split(",") if t.strip()]
        if tag_list:
            mongo_filter["tags"] = {"$all": tag_list}
    date_filter: dict = {}
    if date_from:
        date_filter["$gte"] = date_from
    if date_to:
        date_filter["$lte"] = date_to
    if date_filter:
        mongo_filter["document_date"] = date_filter


def _to_summary(doc: dict) -> DocumentSummary:
    return DocumentSummary(
        id=str(doc["_id"]),
        original_filename=doc.get("original_filename", ""),
        category=doc.get("category", ""),
        tags=doc.get("tags", []),
        summary=doc.get("summary", ""),
        document_date=doc.get("document_date"),
        document_specific_metadata=doc.get("document_specific_metadata", {}),
        ingested_at=doc.get("ingested_at", datetime.utcnow()).isoformat(),
        source=doc.get("source", ""),
        score=doc.get("score"),
    )
