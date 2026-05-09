"""
Stage 1: OCR / VLM

PDF input:  extract embedded text; fall back to image rendering + vision if
            embedded text is absent or shorter than 50 characters.
Image input: send bytes to LLMClient vision().

See PIPELINE_SPEC.md for full prompt templates and fallback logic.
"""
import io
import sys
from app.inference.llm_client import LLMClient
from app.config import settings


MIN_EMBEDDED_TEXT_LEN = 50


async def run(file_bytes: bytes, mime_type: str) -> str:
    if settings.pipeline_mode == "vision_llm":
        return await _run_vision_llm(file_bytes, mime_type)

    if mime_type == "application/pdf":
        return await _process_pdf(file_bytes)
    else:
        return await _process_image(file_bytes)


async def _run_vision_llm(file_bytes: bytes, mime_type: str) -> str:
    """
    Attempt OCR using the LLM model (LLM_MODEL_LOCAL) directly via its vision
    capability.  If the model does not support vision (or the capability check
    fails), emit a warning and fall back to the normal OCR path.
    """
    from app.inference.ollama_backend import OllamaBackend

    model = settings.llm_model_local
    base_url = settings.ollama_base_url
    client = OllamaBackend(model=model, base_url=base_url)

    # Check whether the model supports vision.
    has_vision = False
    try:
        model_info = await client._client.show(model)
        capabilities = getattr(model_info, "capabilities", None) or []
        has_vision = "vision" in capabilities
        if not has_vision:
            print(
                f"WARNING: LLM model '{model}' does not support vision. "
                "Falling back to OCR model.",
                file=sys.stderr,
            )
    except Exception as exc:
        print(
            f"WARNING: Could not determine vision capability for model '{model}' "
            f"({exc}). Falling back to OCR model.",
            file=sys.stderr,
        )

    if not has_vision:
        # Fall through to the normal OCR path.
        if mime_type == "application/pdf":
            return await _process_pdf(file_bytes)
        else:
            return await _process_image(file_bytes)

    # Model supports vision — use it directly.
    if mime_type == "application/pdf":
        embedded = _extract_pdf_text(file_bytes)
        if len(embedded.strip()) >= MIN_EMBEDDED_TEXT_LEN:
            return embedded
        image_bytes = _render_pdf_to_image(file_bytes)
        return await client.vision(image_bytes=image_bytes)
    else:
        return await client.vision(image_bytes=file_bytes)


async def _process_pdf(file_bytes: bytes) -> str:
    embedded = _extract_pdf_text(file_bytes)
    if len(embedded.strip()) >= MIN_EMBEDDED_TEXT_LEN:
        return embedded
    # Fall back: render first page as image and use vision
    image_bytes = _render_pdf_to_image(file_bytes)
    return await _process_image(image_bytes)


async def _process_image(image_bytes: bytes) -> str:
    client = LLMClient(stage="ocr")
    return await client.vision(image_bytes=image_bytes)


def _extract_pdf_text(file_bytes: bytes) -> str:
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(file_bytes))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def _render_pdf_to_image(file_bytes: bytes) -> bytes:
    # TODO: render first page via pdf2image or pypdfium2
    # Requires poppler installation. See PIPELINE_SPEC.md.
    raise NotImplementedError(
        "PDF-to-image rendering not yet implemented. "
        "Install pdf2image + poppler and implement this function per PIPELINE_SPEC.md."
    )
