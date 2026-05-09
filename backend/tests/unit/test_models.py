import pytest
from pydantic import ValidationError
from app.models.document import (
    DocumentStructured,
    IngestResponse,
    SearchResponse,
    DocumentSummary,
    HealthResponse,
)


class TestDocumentStructured:
    def test_valid(self):
        data = {
            "category": "receipt",
            "tags": ["ikea", "furniture"],
            "document_date": "2026-05-01",
            "summary": "Receipt from IKEA.",
            "language": "en",
            "document_specific_metadata": {"store": "IKEA", "total": "€42.00"},
        }
        model = DocumentStructured.model_validate(data)
        assert model.category == "receipt"

    def test_missing_required_field(self):
        with pytest.raises(ValidationError):
            DocumentStructured.model_validate({"tags": ["x"]})

    def test_null_document_date(self):
        data = {
            "category": "other",
            "tags": [],
            "document_date": None,
            "summary": "Unknown document.",
            "language": "de",
        }
        model = DocumentStructured.model_validate(data)
        assert model.document_date is None


class TestIngestResponse:
    def test_valid(self):
        resp = IngestResponse(
            document_id="abc123",
            category="invoice",
            tags=["vendor"],
            summary="An invoice.",
            document_date="2026-01-15",
            document_specific_metadata={},
            ocr_model="llava",
            llm_model="mistral",
            embedding_model="nomic-embed-text",
            processing_status="done",
            error_message=None,
        )
        assert resp.processing_status == "done"

    def test_error_status(self):
        resp = IngestResponse(
            document_id="abc123",
            category="",
            tags=[],
            summary="",
            document_date=None,
            document_specific_metadata={},
            ocr_model="llava",
            llm_model="mistral",
            embedding_model="nomic-embed-text",
            processing_status="error",
            error_message="OCR failed",
        )
        assert resp.error_message == "OCR failed"


class TestHealthResponse:
    def test_valid(self):
        resp = HealthResponse(
            status="ok",
            mongodb="connected",
            chromadb="connected",
            ocr_backend="local",
            llm_backend="local",
            embedding_backend="local",
            version="0.1.0",
        )
        assert resp.status == "ok"
