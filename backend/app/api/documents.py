from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from bson import ObjectId
from bson.errors import InvalidId

from app.config import settings
from app.db.mongo import get_db
from app.models.document import DocumentDetail

router = APIRouter()


@router.get("/documents/{doc_id}", response_model=DocumentDetail)
async def get_document(doc_id: str):
    doc = await _fetch(doc_id)
    return DocumentDetail(
        id=str(doc["_id"]),
        file_hash=doc.get("file_hash", ""),
        original_filename=doc.get("original_filename", ""),
        file_path=doc.get("file_path", ""),
        mime_type=doc.get("mime_type", ""),
        ingested_at=doc.get("ingested_at").isoformat() if doc.get("ingested_at") else "",
        source=doc.get("source", ""),
        ocr_text=doc.get("ocr_text", ""),
        category=doc.get("category", ""),
        tags=doc.get("tags", []),
        document_date=doc.get("document_date"),
        summary=doc.get("summary", ""),
        language=doc.get("language", ""),
        document_specific_metadata=doc.get("document_specific_metadata", {}),
        ocr_model=doc.get("ocr_model", ""),
        llm_model=doc.get("llm_model", ""),
        embedding_model=doc.get("embedding_model", ""),
        chroma_id=doc.get("chroma_id", ""),
        processing_status=doc.get("processing_status", ""),
        error_message=doc.get("error_message"),
    )


@router.get("/documents/{doc_id}/file")
async def get_document_file(doc_id: str):
    doc = await _fetch(doc_id)
    file_path = doc.get("file_path", "")
    path = Path(file_path)
    if not path.is_absolute():
        path = Path(settings.storage_path).parent / file_path

    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found on disk")

    return FileResponse(
        path=str(path),
        media_type=doc.get("mime_type", "application/octet-stream"),
        filename=doc.get("original_filename", path.name),
    )


async def _fetch(doc_id: str) -> dict:
    try:
        oid = ObjectId(doc_id)
    except InvalidId:
        raise HTTPException(status_code=404, detail="Invalid document ID")

    db = get_db()
    doc = await db["documents"].find_one({"_id": oid})
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc
