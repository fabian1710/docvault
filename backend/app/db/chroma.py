import chromadb
from chromadb import AsyncHttpClient, Collection
from app.config import settings

_client: chromadb.AsyncHttpClient | None = None
COLLECTION_NAME = "documents"


async def get_client() -> chromadb.AsyncHttpClient:
    global _client
    if _client is None:
        _client = await chromadb.AsyncHttpClient(
            host=settings.chromadb_host,
            port=settings.chromadb_port,
        )
    return _client


async def get_collection() -> Collection:
    client = await get_client()
    return await client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


async def ping() -> bool:
    try:
        client = await get_client()
        await client.heartbeat()
        return True
    except Exception:
        return False
