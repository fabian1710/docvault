from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.config import settings

_client: AsyncIOMotorClient | None = None


def get_client() -> AsyncIOMotorClient:
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(settings.mongodb_uri)
    return _client


def get_db() -> AsyncIOMotorDatabase:
    return get_client()[settings.mongodb_db]


async def ping() -> bool:
    try:
        await get_client().admin.command("ping")
        return True
    except Exception:
        return False


async def ensure_indexes() -> None:
    db = get_db()
    collection = db["documents"]
    await collection.create_index("file_hash")
    await collection.create_index("category")
    await collection.create_index("tags")
    await collection.create_index("document_date")
    await collection.create_index("processing_status")
    # Default text index treats root field `language` as stemmer override (must be a
    # Mongo text language or unset). We store BCP-47 in `language`, so use a dummy key.
    fts_name = "fulltext_index"
    fts_override = "mongo_fulltext_language"
    async for idx in collection.list_indexes():
        if idx.get("name") != fts_name:
            continue
        current = idx.get("languageOverride") or idx.get("language_override") or "language"
        if current != fts_override:
            await collection.drop_index(fts_name)
        break
    await collection.create_index(
        [("ocr_text", "text"), ("document_specific_metadata", "text")],
        name=fts_name,
        language_override=fts_override,
    )
