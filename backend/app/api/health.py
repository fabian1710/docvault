from fastapi import APIRouter
from app.config import settings
from app.db.mongo import ping as mongo_ping
from app.db.chroma import ping as chroma_ping
from app.models.document import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health():
    mongo_ok = await mongo_ping()
    chroma_ok = await chroma_ping()

    overall = "ok"
    if not mongo_ok or not chroma_ok:
        overall = "degraded"

    return HealthResponse(
        status=overall,
        mongodb="connected" if mongo_ok else "error",
        chromadb="connected" if chroma_ok else "error",
        ocr_backend=settings.ocr_backend if settings.ocr_model_local or settings.ocr_model_cloud else "unavailable",
        llm_backend=settings.llm_backend if settings.llm_model_local or settings.llm_model_cloud else "unavailable",
        embedding_backend=settings.embedding_backend if settings.embedding_model_local or settings.embedding_model_cloud else "unavailable",
        version=settings.version,
    )
