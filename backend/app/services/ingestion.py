"""
Ingestion service — orchestrates the three-stage pipeline.

Failure in any stage: document is marked error and nothing is persisted.
"""
import hashlib
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

from bson import ObjectId

from app.config import settings
from app.db.mongo import get_db
from app.inference.llm_client import configured_model_for_stage
from app.models.document import IngestResponse, ProcessingStatus, Source
from app.pipeline import ocr, structuring, embedding


ALLOWED_MIME_TYPES = {
    "application/pdf",
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/tiff",
}


async def ingest_document(
    file_bytes: bytes,
    filename: str,
    mime_type: str,
    source: str,
) -> IngestResponse:
    if mime_type not in ALLOWED_MIME_TYPES:
        raise ValueError(f"Unsupported MIME type: {mime_type}")

    file_hash = hashlib.sha256(file_bytes).hexdigest()
    doc_id = ObjectId()
    str_id = str(doc_id)

    # Persist file to storage before pipeline (so we always have the original)
    file_path = _store_file(file_bytes, filename, str_id)

    db = get_db()
    collection = db["documents"]

    analysis_models = _analysis_models()

    # Insert placeholder record so we can update it on error
    doc = {
        "_id": doc_id,
        "file_hash": file_hash,
        "original_filename": filename,
        "file_path": file_path,
        "mime_type": mime_type,
        "ingested_at": datetime.now(timezone.utc),
        "source": source,
        "ocr_text": "",
        "category": "",
        "tags": [],
        "document_date": None,
        "summary": "",
        "language": "",
        "document_specific_metadata": {},
        "ocr_model": analysis_models["ocr_model"],
        "llm_model": analysis_models["llm_model"],
        "embedding_model": analysis_models["embedding_model"],
        "chroma_id": "",
        "processing_status": ProcessingStatus.processing,
        "error_message": None,
    }
    await collection.insert_one(doc)

    try:
        ocr_text = await ocr.run(file_bytes, mime_type)
        structured = await structuring.run(ocr_text)
        chroma_id = await embedding.run(structured, str_id)

        await collection.update_one(
            {"_id": doc_id},
            {"$set": {
                "ocr_text": ocr_text,
                "category": structured.category,
                "tags": structured.tags,
                "document_date": structured.document_date,
                "summary": structured.summary,
                "language": structured.language,
                "document_specific_metadata": structured.document_specific_metadata,
                "ocr_model": analysis_models["ocr_model"],
                "llm_model": analysis_models["llm_model"],
                "embedding_model": analysis_models["embedding_model"],
                "chroma_id": chroma_id,
                "processing_status": ProcessingStatus.done,
            }},
        )

        return IngestResponse(
            document_id=str_id,
            category=structured.category,
            tags=structured.tags,
            summary=structured.summary,
            document_date=structured.document_date,
            document_specific_metadata=structured.document_specific_metadata,
            ocr_model=analysis_models["ocr_model"],
            llm_model=analysis_models["llm_model"],
            embedding_model=analysis_models["embedding_model"],
            processing_status=ProcessingStatus.done,
            error_message=None,
        )

    except Exception as exc:
        error_msg = str(exc)
        await collection.update_one(
            {"_id": doc_id},
            {"$set": {
                "processing_status": ProcessingStatus.error,
                "error_message": error_msg,
            }},
        )
        return IngestResponse(
            document_id=str_id,
            category="",
            tags=[],
            summary="",
            document_date=None,
            document_specific_metadata={},
            ocr_model=analysis_models["ocr_model"],
            llm_model=analysis_models["llm_model"],
            embedding_model=analysis_models["embedding_model"],
            processing_status=ProcessingStatus.error,
            error_message=error_msg,
        )


def _analysis_models() -> dict[str, str]:
    return {
        "ocr_model": configured_model_for_stage("ocr"),
        "llm_model": configured_model_for_stage("llm_structuring"),
        "embedding_model": configured_model_for_stage("embedding"),
    }


def _store_file(file_bytes: bytes, filename: str, doc_id: str) -> str:
    storage = Path(settings.storage_path)
    storage.mkdir(parents=True, exist_ok=True)
    suffix = Path(filename).suffix
    dest = storage / f"{doc_id}{suffix}"
    dest.write_bytes(file_bytes)
    return str(dest.relative_to(storage.parent) if storage.parent != Path(".") else dest)
