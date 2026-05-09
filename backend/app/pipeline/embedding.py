"""
Stage 3: Embedding

Concatenates summary + tags + serialised document_specific_metadata values,
embeds the result, and stores in ChromaDB.

See PIPELINE_SPEC.md for embedding input construction details.
"""
import json
import uuid
from app.inference.llm_client import LLMClient
from app.models.document import DocumentStructured


def build_embedding_input(structured: DocumentStructured) -> str:
    parts = [structured.summary]
    if structured.tags:
        parts.append(" ".join(structured.tags))
    if structured.document_specific_metadata:
        meta_values = " ".join(str(v) for v in structured.document_specific_metadata.values())
        parts.append(meta_values)
    return " ".join(parts)


async def run(structured: DocumentStructured, mongo_id: str) -> str:
    """Embeds the document and stores the vector in ChromaDB. Returns chroma_id."""
    from app.db.chroma import get_collection

    text = build_embedding_input(structured)
    client = LLMClient(stage="embedding")
    vector = await client.embed(text=text)

    chroma_id = str(uuid.uuid4())
    collection = await get_collection()
    await collection.add(
        ids=[chroma_id],
        embeddings=[vector],
        metadatas=[{
            "mongo_id": mongo_id,
            "category": structured.category,
            "document_date": structured.document_date or "",
            "embedding_model": client.model,
        }],
    )
    return chroma_id
