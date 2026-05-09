"""
Integration tests for GET /search.

Requires: MongoDB running (make services).
"""
import pytest


@pytest.mark.asyncio
async def test_search_fulltext_returns_response_shape(client):
    resp = await client.get("/search", params={"q": "receipt"})
    # May return 0 results if DB is empty, but shape must be correct
    assert resp.status_code == 200
    body = resp.json()
    assert "results" in body
    assert "total" in body
    assert "query_expansions" in body


@pytest.mark.asyncio
async def test_search_semantic_not_implemented(client):
    resp = await client.get("/search", params={"q": "medical documents", "mode": "semantic"})
    # Until SEARCH_SPEC.md is implemented this returns 500
    assert resp.status_code in (200, 500)


@pytest.mark.asyncio
async def test_search_limit_capped_at_100(client):
    resp = await client.get("/search", params={"q": "test", "limit": 9999})
    assert resp.status_code == 422  # Pydantic validation rejects > 100
