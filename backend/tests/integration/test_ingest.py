"""
Integration tests for POST /ingest.

Requires: MongoDB + ChromaDB running (make services).
Pipeline stages are mocked so no Ollama/LiteLLM needed.
"""
import pytest
from unittest.mock import AsyncMock, patch


@pytest.mark.asyncio
async def test_ingest_multipart_telegram_whitelist_rejected(client):
    """Non-whitelisted Telegram user ID must receive HTTP 403."""
    import io
    from app.config import settings

    # Temporarily set an empty whitelist
    original = settings.telegram_allowed_user_ids
    settings.telegram_allowed_user_ids = ""

    files = {"file": ("receipt.jpg", io.BytesIO(b"fake"), "image/jpeg")}
    data = {"source": "telegram", "telegram_user_id": "9999999"}

    resp = await client.post("/ingest", files=files, data=data)
    assert resp.status_code == 403

    settings.telegram_allowed_user_ids = original


@pytest.mark.asyncio
async def test_ingest_unsupported_mime(client):
    """Unsupported MIME type must return 415."""
    import io

    files = {"file": ("doc.docx", io.BytesIO(b"fake"), "application/vnd.openxmlformats")}
    data = {"source": "webui"}

    resp = await client.post("/ingest", files=files, data=data)
    assert resp.status_code == 415


@pytest.mark.asyncio
async def test_ingest_json_invalid_base64(client):
    resp = await client.post("/ingest/json", json={
        "file_base64": "!!!not-valid-base64!!!",
        "filename": "test.pdf",
        "mime_type": "application/pdf",
        "source": "cli",
    })
    assert resp.status_code == 400
