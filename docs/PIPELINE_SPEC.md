# DocVault — Pipeline Specification

**Status:** Draft — must be completed before pipeline implementation begins.

**Scope:** OCR stage, LLM structuring stage, embedding stage — prompts, fallback logic, model config, retry behaviour.

Read in conjunction with `SPEC.md` Section 11 (Analysis Pipeline) and Section 4 (Inference Abstraction Layer).

---

## Open questions to resolve before implementation (from SPEC.md Section 13)

- **Q3:** Which specific Ollama model names are used for each stage? Must be chosen and added to `.env.example`.

---

## Required sections (to be filled in before implementation)

### Stage 1: OCR / VLM

1. **PDF embedded text extraction** — library choice, minimum length threshold (currently 50 chars in code)
2. **PDF-to-image fallback** — library choice (pdf2image / pypdfium2), resolution, format
3. **Vision prompt** — exact prompt used for image OCR
4. **Error handling** — what happens if OCR returns empty text

### Stage 2: LLM Structuring

1. **Full system prompt** — exact text (draft in `structuring.py`, needs review)
2. **User prompt template** — exact text
3. **Retry prompt template** — exact text
4. **Validation rules** — which fields are mandatory vs nullable
5. **Category taxonomy** — exhaustive list of allowed category values

### Stage 3: Embedding

1. **Embedding input construction** — exact concatenation format (draft in `embedding.py`)
2. **ChromaDB collection config** — distance metric, index settings
3. **Dimensionality** — expected vector dimensions per model

### Model Configuration

| Stage | Recommended local model | Recommended cloud model |
|---|---|---|
| OCR/VLM | TBD | TBD |
| LLM structuring | TBD | TBD |
| Embedding | TBD | TBD |
