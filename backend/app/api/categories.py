from fastapi import APIRouter
from app.db.mongo import get_db
from app.models.document import CategoriesResponse, TagsResponse

router = APIRouter()


@router.get("/categories", response_model=CategoriesResponse)
async def list_categories():
    db = get_db()
    pipeline = [
        {"$match": {"processing_status": "done"}},
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    results = await db["documents"].aggregate(pipeline).to_list(length=None)
    return CategoriesResponse(
        categories=[{"name": r["_id"], "count": r["count"]} for r in results if r["_id"]]
    )


@router.get("/tags", response_model=TagsResponse)
async def list_tags():
    db = get_db()
    pipeline = [
        {"$match": {"processing_status": "done"}},
        {"$unwind": "$tags"},
        {"$group": {"_id": "$tags", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    results = await db["documents"].aggregate(pipeline).to_list(length=None)
    return TagsResponse(
        tags=[{"name": r["_id"], "count": r["count"]} for r in results if r["_id"]]
    )
