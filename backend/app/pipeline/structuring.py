"""
Stage 2: LLM Structuring

Sends OCR text to the LLM and requests a strict JSON response.
Validates against DocumentStructured. Retries once with a corrective prompt
on validation failure.

See PIPELINE_SPEC.md for the full prompt template.
"""
import json
from app.inference.llm_client import LLMClient
from app.models.document import DocumentStructured

SYSTEM_PROMPT = """\
You are a document classification assistant. Given raw text extracted from a document,
return a single JSON object with exactly these fields:
- category: string (e.g. receipt, invoice, medical, legal, certificate, contract, other)
- tags: array of strings — relevant keywords and labels
- document_date: ISO 8601 date string (YYYY-MM-DD) or null if not found
- summary: 1–3 sentence human-readable description
- language: BCP 47 language code (e.g. de, en, fr)
- document_specific_metadata: object with key-value pairs specific to this document type

Return ONLY valid JSON. No markdown, no code fences, no explanation.
"""

USER_PROMPT_TEMPLATE = """\
Here is the extracted text from the document:

{ocr_text}

Return the JSON classification object."""

RETRY_PROMPT_TEMPLATE = """\
Your previous response was not valid JSON or did not match the required schema.
Error: {error}

Try again. Return ONLY the JSON object with fields: category, tags, document_date,
summary, language, document_specific_metadata.

Document text:
{ocr_text}"""


async def run(ocr_text: str) -> DocumentStructured:
    client = LLMClient(stage="llm_structuring")

    raw = await client.complete(
        prompt=USER_PROMPT_TEMPLATE.format(ocr_text=ocr_text),
        system=SYSTEM_PROMPT,
    )

    try:
        return _parse(raw)
    except Exception as first_error:
        # Single retry with corrective prompt
        raw2 = await client.complete(
            prompt=RETRY_PROMPT_TEMPLATE.format(error=str(first_error), ocr_text=ocr_text),
            system=SYSTEM_PROMPT,
        )
        return _parse(raw2)


def _parse(raw: str) -> DocumentStructured:
    text = raw.strip()
    # Strip optional markdown code fence
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    data = json.loads(text)
    return DocumentStructured.model_validate(data)
