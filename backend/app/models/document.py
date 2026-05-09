from pydantic import BaseModel, Field
from typing import Any, Optional
from datetime import datetime
from enum import Enum


class Source(str, Enum):
    telegram = "telegram"
    webui = "webui"
    cli = "cli"


class ProcessingStatus(str, Enum):
    pending = "pending"
    processing = "processing"
    done = "done"
    error = "error"


# ── Ingest ───────────────────────────────────────────────────────────────────

class IngestJsonRequest(BaseModel):
    file_base64: str
    filename: str
    mime_type: str
    source: str = "cli"


class IngestResponse(BaseModel):
    document_id: str
    category: str
    tags: list[str]
    summary: str
    document_date: Optional[str]
    document_specific_metadata: dict[str, Any]
    ocr_model: str
    llm_model: str
    embedding_model: str
    processing_status: str
    error_message: Optional[str]


# ── Search ───────────────────────────────────────────────────────────────────

class DocumentSummary(BaseModel):
    id: str
    original_filename: str
    category: str
    tags: list[str]
    summary: str
    document_date: Optional[str]
    document_specific_metadata: dict[str, Any]
    ingested_at: str
    source: str
    score: Optional[float]


class SearchResponse(BaseModel):
    results: list[DocumentSummary]
    total: int
    query_expansions: list[str]


# ── Document detail ───────────────────────────────────────────────────────────

class DocumentDetail(BaseModel):
    id: str
    file_hash: str
    original_filename: str
    file_path: str
    mime_type: str
    ingested_at: str
    source: str
    ocr_text: str
    category: str
    tags: list[str]
    document_date: Optional[str]
    summary: str
    language: str
    document_specific_metadata: dict[str, Any]
    ocr_model: str
    llm_model: str
    embedding_model: str
    chroma_id: str
    processing_status: str
    error_message: Optional[str]


# ── Taxonomy ─────────────────────────────────────────────────────────────────

class CategoryCount(BaseModel):
    name: str
    count: int


class CategoriesResponse(BaseModel):
    categories: list[CategoryCount]


class TagCount(BaseModel):
    name: str
    count: int


class TagsResponse(BaseModel):
    tags: list[TagCount]


# ── Health ───────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    mongodb: str
    chromadb: str
    ocr_backend: str
    llm_backend: str
    embedding_backend: str
    version: str


# ── Pipeline-internal ─────────────────────────────────────────────────────────

class DocumentStructured(BaseModel):
    """Output of the LLM structuring stage — validated before persistence."""
    category: str
    tags: list[str]
    document_date: Optional[str]
    summary: str
    language: str
    document_specific_metadata: dict[str, Any] = Field(default_factory=dict)
