import base64
from typing import Annotated, Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.config import settings
from app.models.document import IngestJsonRequest, IngestResponse
from app.services.ingestion import ingest_document

router = APIRouter()

ALLOWED_MIME_TYPES = {
    "application/pdf",
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/tiff",
}


@router.post("/ingest", response_model=IngestResponse)
async def ingest_multipart(
    file: UploadFile = File(...),
    source: str = Form(...),
    telegram_user_id: Optional[int] = Form(None),
):
    if source == "telegram":
        if telegram_user_id is None:
            raise HTTPException(status_code=400, detail="telegram_user_id is required for source=telegram")
        if telegram_user_id not in settings.allowed_telegram_user_ids:
            raise HTTPException(status_code=403, detail="Telegram user not authorised")

    mime_type = file.content_type or ""
    if mime_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=415, detail=f"Unsupported MIME type: {mime_type}")

    file_bytes = await file.read()
    result = await ingest_document(
        file_bytes=file_bytes,
        filename=file.filename or "upload",
        mime_type=mime_type,
        source=source,
    )

    if result.processing_status == "error":
        raise HTTPException(status_code=500, detail=result.error_message)

    return result


@router.post("/ingest/json", response_model=IngestResponse)
async def ingest_json(body: IngestJsonRequest):
    try:
        file_bytes = base64.b64decode(body.file_base64)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid base64 in file_base64")

    if body.mime_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=415, detail=f"Unsupported MIME type: {body.mime_type}")

    result = await ingest_document(
        file_bytes=file_bytes,
        filename=body.filename,
        mime_type=body.mime_type,
        source=body.source,
    )

    if result.processing_status == "error":
        raise HTTPException(status_code=500, detail=result.error_message)

    return result
