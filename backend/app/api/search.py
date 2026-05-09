from typing import Optional
from fastapi import APIRouter, Query
from app.models.document import SearchResponse
from app.services import search as search_service

router = APIRouter()


@router.get("/search", response_model=SearchResponse)
async def search(
    q: str = Query(..., description="Search query string"),
    mode: str = Query("fulltext", description="fulltext | semantic"),
    category: Optional[str] = Query(None),
    tags: Optional[str] = Query(None, description="Comma-separated tag filter"),
    date_from: Optional[str] = Query(None, description="ISO 8601 lower bound for document_date"),
    date_to: Optional[str] = Query(None, description="ISO 8601 upper bound for document_date"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    return await search_service.search(
        q=q,
        mode=mode,
        category=category,
        tags=tags,
        date_from=date_from,
        date_to=date_to,
        limit=limit,
        offset=offset,
    )
