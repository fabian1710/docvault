# DocVault — System Specification

**Version:** 1.1
**Date:** May 2026
**Status:** Living document — update before changing architecture or API contracts

---

> **This is the top-level specification document for the DocVault project.**
> It defines the overall architecture, data model, API contract, and testing philosophy.
> Lower-level spec documents exist alongside this one and must be read in conjunction with it.
> All agents working on this codebase must read this document **and** the lower-level spec
> relevant to their assigned module before writing a single line of code.
> If a lower-level spec does not yet exist for your module, create it first and submit it for
> review before starting implementation.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Specification Document Hierarchy](#2-specification-document-hierarchy)
3. [System Architecture](#3-system-architecture)
4. [Inference Abstraction Layer](#4-inference-abstraction-layer)
5. [Data Model](#5-data-model)
6. [API Contract](#6-api-contract)
7. [Project Structure](#7-project-structure)
8. [Testing Philosophy](#8-testing-philosophy)
9. [Developer Workflow (Makefile)](#9-developer-workflow-makefile)
10. [Input Channels](#10-input-channels)
11. [Analysis Pipeline](#11-analysis-pipeline)
12. [Frontend](#12-frontend)
13. [Open Questions](#13-open-questions)

---

## 1. Project Overview

DocVault is a local-first document management system built to solve the problem of physical document chaos: receipts, doctor letters, certificates, invoices, and other documents that pile up and become impossible to find when needed.

The system ingests documents through multiple input channels, runs them through an analysis pipeline that extracts text, classifies them, and generates searchable metadata, then makes them retrievable through both a structured web interface and a natural-language chat interface.

### 1.1 Core Goals

- Ingest any document (PDF or image) from three channels: Telegram bot, web UI, CLI script
- Extract text via OCR or VLM analysis
- Classify and structure documents using an LLM: category, tags, date, description, keywords, and document-specific structured metadata
- Store structured metadata in MongoDB and vector embeddings in ChromaDB
- Retrieve documents via fulltext + filter search and via semantic chat-style queries
- Run fully locally — no cloud hosting, no authentication requirements
- Support local inference (Ollama) and cloud API inference as independently configurable backends per pipeline stage

### 1.2 Non-Goals (v1)

- Multi-user support or authentication
- Cloud hosting or remote access
- Document editing or annotation
- Mobile-native app
- Real-time collaboration

---

## 2. Specification Document Hierarchy

This project uses a layered specification model. The table below lists all spec documents, their scope, and which agents must read them.

| Document | Scope | Mandatory for |
|---|---|---|
| `SPEC.md` (this document) | Architecture, data model, API contract, testing philosophy | All agents |
| `FRONTEND_STYLE.md` | React/TypeScript conventions, component patterns, file structure | Frontend agents |
| `BACKEND_STYLE.md` | Python/FastAPI conventions, service layer patterns, error handling | Backend agents |
| `VISUAL_GUIDELINES.md` | Design tokens, UI components, spacing, typography, color palette | Frontend agents |
| `PIPELINE_SPEC.md` | OCR, LLM structuring, embedding — prompts, retry logic, model config | Pipeline agents |
| `SEARCH_SPEC.md` | Query decomposition, ranking, fulltext index, semantic retrieval | Search/retrieval agents |
| `TELEGRAM_SPEC.md` | Bot setup, cron loop, whitelist enforcement, reply format | Telegram bot agents |

**Rule:** no agent may begin implementation without having read this document and the lower-level spec for their module. The lower-level specs are the source of truth for implementation details. This document is the source of truth for contracts between modules.

**On technology versions:** this spec does not pin specific version numbers for any library or framework. Before starting implementation of any module, the responsible agent must search for the latest stable version of each dependency and use that. Version numbers must be recorded in the relevant `requirements.txt` or `package.json` at implementation time, not in this spec.

---

## 3. System Architecture

### 3.1 High-Level Flow

All three input channels funnel into a single FastAPI ingestion endpoint. The analysis pipeline then runs sequentially. The React frontend communicates exclusively with FastAPI — it never talks to MongoDB or ChromaDB directly.

```
┌──────────────────────────────────────────────────────────────────────┐
│ Input channels          │ FastAPI backend │ Pipeline      │ Storage  │
│                         │                 │               │          │
│  Telegram bot ──────────┤                 │  1. OCR/VLM ──┤─► MongoDB│
│  (cron + whitelist)     │  POST /ingest ──┤  2. LLM       │          │
│  text msg = search ─────┤  GET  /search   │     structure │          │
│                         │                 │  3. Embed ────┤─► Chroma │
│  Web UI ────────────────┤                 │               │          │
│  (file upload + search) │                 │               │          │
│                         │                 │               │          │
│  CLI script ────────────┤                 │               │          │
│  (local file path)      │                 │               │          │
└──────────────────────────────────────────────────────────────────────┘
                          ▲
                          │ HTTP (all reads + writes)
                          │
                    React + Vite
                    (Web UI)
```

### 3.2 Component Map

| Component | Technology | Role |
|---|---|---|
| Web UI | React + Vite + TypeScript (latest stable) | Upload, search, filter, chat retrieval |
| Backend | Python + FastAPI (latest stable) | All ingestion and search endpoints |
| Analysis pipeline | Python (within backend process) | OCR → LLM structuring → Embedding |
| Primary store | MongoDB (latest stable) | Structured metadata + raw OCR text |
| Vector store | ChromaDB (latest stable) | Embedding index for semantic search |
| Telegram bot | Python (separate process) | Polls Telegram, calls /ingest or /search, sends reply |
| CLI script | Python | Accepts local file path, calls /ingest |
| Local inference | Ollama (latest stable) | On-device models for any pipeline stage |
| Cloud inference | LiteLLM (latest stable) | Unified cloud API abstraction for any pipeline stage |

### 3.3 Ingestion Flow (sequential, no partial results)

```
Document received (file bytes or base64-encoded string)
        │
        ▼
Stage 1: OCR / VLM
        │ raw extracted text
        ▼
Stage 2: LLM structuring
        │ category, tags, date, summary, language, document_specific_metadata
        ▼
Stage 3: Embedding
        │ float vector
        ▼
Persist ──► MongoDB  (metadata + raw OCR text)
        └── ChromaDB (vector + document ID)
        │
        ▼
Return IngestResponse to caller
(Telegram bot forwards this as a reply message)
```

If any stage fails, the document is marked `processing_status=error`, the error is recorded in `error_message`, and nothing is written to storage. There are no partial writes.

### 3.4 Retrieval Flow

The web UI and chat interface both send requests to `GET /search`. FastAPI handles two modes:

- **Fulltext + filter:** queries MongoDB using a text index on `ocr_text` and `document_specific_metadata`, filtered by `category`, `tags`, and `document_date` range
- **Semantic / chat:** the query is decomposed into multiple sub-queries by an LLM, each sub-query is embedded, ChromaDB returns nearest-neighbour document IDs, MongoDB is then fetched to assemble full results

**The frontend always goes through FastAPI for all reads and writes.** It never contacts MongoDB or ChromaDB directly.

---

## 4. Inference Abstraction Layer

This is a critical architectural concern. All inference calls across all pipeline stages are routed through a single `LLMClient` abstraction. Neither the pipeline nor any other application code ever calls Ollama or a cloud provider directly.

### 4.1 Per-Stage Backend Selection

Each pipeline stage independently selects its inference backend via environment variables. This allows, for example, running OCR locally while using a cloud LLM for structuring and a local model for embedding.

| Stage | Backend env var | Default |
|---|---|---|
| OCR / VLM | `OCR_BACKEND` | `local` |
| LLM structuring | `LLM_BACKEND` | `local` |
| Embedding | `EMBEDDING_BACKEND` | `local` |

Valid values for each: `local` | `cloud`

### 4.2 LLMClient — Unified Abstraction

All pipeline stages interact with a single `LLMClient` class. The class is initialised with a stage identifier and resolves the correct backend and model from the environment at construction time. Calling code is completely unaware of whether it is talking to Ollama or a cloud provider.

```python
# Example usage — pipeline code only ever sees this interface

client = LLMClient(stage="llm_structuring")
response = await client.complete(prompt="...", system="...")

client = LLMClient(stage="embedding")
vector = await client.embed(text="...")

client = LLMClient(stage="ocr")
text = await client.vision(image_bytes=b"...")
```

The `LLMClient` class is responsible for:

- Reading the stage-specific backend env var (`LLM_BACKEND`, `OCR_BACKEND`, `EMBEDDING_BACKEND`)
- Routing to the correct underlying implementation (Ollama for `local`, LiteLLM for `cloud`)
- All retry logic, timeout handling, and error normalisation
- Returning a consistent response shape regardless of provider

### 4.3 Cloud Provider: LiteLLM

For cloud inference, the project uses **LiteLLM** as the abstraction library. LiteLLM provides a unified Python API compatible with OpenAI, Anthropic, Google, Mistral, and many other providers. Switching cloud providers requires only an environment variable change — zero code changes.

LiteLLM is used exclusively inside `LLMClient`. No other module imports or references LiteLLM directly.

**Before implementing:** search for the latest stable version of LiteLLM and verify the current API for `completion`, `embedding`, and any vision calls, as the library evolves quickly.

### 4.4 Local Provider: Ollama

For local inference, Ollama is called via its HTTP API (or the official Python client if available at implementation time — agent must check). Model names for each stage are configured via environment variables (see Section 7.1).

---

## 5. Data Model

### 5.1 MongoDB Document Schema

Every ingested document maps to a single MongoDB document.

| Field | Type | Description |
|---|---|---|
| `_id` | ObjectId | Auto-generated primary key |
| `file_hash` | string | SHA-256 of the original file bytes — stored for deduplication reference |
| `original_filename` | string | File name at ingest time |
| `file_path` | string | Path to stored file on disk, relative to `STORAGE_PATH` |
| `mime_type` | string | Detected MIME type (`application/pdf`, `image/jpeg`, `image/png`, etc.) |
| `ingested_at` | datetime (UTC) | Timestamp of ingest |
| `source` | enum | `telegram` \| `webui` \| `cli` |
| `ocr_text` | string | Full raw text extracted by OCR/VLM — fulltext indexed |
| `category` | string | LLM-assigned top-level category (e.g. `receipt`, `medical`, `legal`, `certificate`) |
| `tags` | string[] | LLM-generated keywords and labels |
| `document_date` | date \| null | Date found in the document content (ISO 8601), nullable |
| `summary` | string | 1–3 sentence human-readable description generated by LLM |
| `language` | string | Detected language code (`de`, `en`, etc.) |
| `document_specific_metadata` | object | Flexible key-value pairs extracted by LLM specific to the document type (see 5.2) |
| `chroma_id` | string | The ID used to store this document's vector in ChromaDB |
| `processing_status` | enum | `pending` \| `processing` \| `done` \| `error` |
| `error_message` | string \| null | Error detail if `processing_status` is `error`, else null |

### 5.2 document_specific_metadata

This field captures structured data that is specific to the document type and cannot be predicted in advance. The LLM extracts whatever key-value pairs are meaningful for the document's category. The schema is open — there is no fixed or enforced set of keys.

Examples:

```json
// Receipt
{ "store": "Merkur", "cashier": "Fabian", "total": "€42.80", "payment_method": "card" }

// Medical letter
{ "doctor": "Dr. Schmidt", "diagnosis_code": "J06.9", "next_appointment": "2026-06-15" }

// Invoice
{ "vendor": "IKEA", "invoice_number": "INV-2024-00821", "due_date": "2026-06-01", "amount_due": "€189.00" }
```

This field is included in the embedding input alongside `summary` and `tags`, so its contents are semantically searchable. It is also included in the MongoDB fulltext index.

### 5.3 ChromaDB Entry

| Field | Description |
|---|---|
| `id` | Matches `chroma_id` in MongoDB |
| `embedding` | Vector generated from `summary` + `tags` + serialised `document_specific_metadata` values |
| `metadata.mongo_id` | String representation of MongoDB `_id` for reverse lookup |
| `metadata.category` | Stored for optional pre-filter before similarity search |
| `metadata.document_date` | Stored for optional date-range pre-filter |

### 5.4 Type Generation — Single Source of Truth

Python Pydantic models are the **single source of truth** for all data shapes. TypeScript types for the frontend are generated automatically from the FastAPI OpenAPI spec and must **never** be defined manually in TypeScript.

**Generation command** (run from the `frontend/` directory):

```bash
npx openapi-typescript http://localhost:8000/openapi.json -o src/types/api.ts
```

This command is available as `npm run gen:types`. It must be re-run whenever any Pydantic model changes. Agents must never hand-write types that correspond to API request or response shapes.

---

## 6. API Contract

> The shapes defined here are authoritative. Pydantic models in the backend must match exactly. TypeScript types in the frontend are derived from these via code generation — never written by hand.

### POST `/ingest`

Accepts a document for ingestion. Triggers the full analysis pipeline synchronously and returns the result.

**The endpoint accepts two distinct request formats, selected by `Content-Type`.**

---

**Format A — `multipart/form-data`** (Web UI and Telegram bot)

The file is uploaded as raw binary in a multipart form. This is the standard browser file upload format and the format used by the Telegram bot when forwarding received documents.

| Field | Type | Required | Description |
|---|---|---|---|
| `file` | binary (multipart part) | Yes | Raw file bytes. Filename and MIME type are read from the multipart part headers. Accepted MIME types: `application/pdf`, `image/jpeg`, `image/png`, `image/webp`, `image/tiff`. |
| `source` | string | Yes | `telegram` \| `webui` |
| `telegram_user_id` | integer | When source=telegram | Telegram numeric user ID — checked against the whitelist before any processing begins. |

---

**Format B — `application/json`** (CLI script)

The file is passed as a base64-encoded string. The CLI script reads the file from the local filesystem, encodes it, and sends it as JSON. This format is only used by the CLI.

```json
{
  "file_base64": "<base64-encoded file bytes>",
  "filename": "receipt_2026_05.pdf",
  "mime_type": "application/pdf",
  "source": "cli"
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `file_base64` | string | Yes | Standard base64-encoded bytes of the file |
| `filename` | string | Yes | Original filename including extension — used for display and MIME fallback |
| `mime_type` | string | Yes | MIME type of the file |
| `source` | string | Yes | Always `cli` for this format |

---

**Response 200: `IngestResponse`**

| Field | Type | Description |
|---|---|---|
| `document_id` | string | MongoDB `_id` of the created document |
| `category` | string | LLM-assigned category |
| `tags` | string[] | LLM-generated tags |
| `summary` | string | LLM-generated summary |
| `document_date` | string \| null | Detected date (ISO 8601) or null |
| `document_specific_metadata` | object | Extracted key-value pairs specific to this document type |
| `processing_status` | string | `done` or `error` |
| `error_message` | string \| null | Error detail if status is error, else null |

**Error responses:**

| Code | Meaning |
|---|---|
| `400` | Invalid file type, unsupported MIME type, or missing required fields |
| `403` | Telegram user ID not in whitelist |
| `415` | Unsupported media type |
| `422` | Pydantic validation error |
| `500` | Pipeline error — body contains `error_message` |

---

### GET `/search`

Searches documents. Supports fulltext+filter and semantic modes. Used by the web UI, the chat interface, and the Telegram bot (for plain-text message queries).

**Query parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `q` | string | required | Search query string |
| `mode` | string | `fulltext` | `fulltext` \| `semantic` |
| `category` | string | — | Filter by category |
| `tags` | string | — | Comma-separated tag filter |
| `date_from` | string | — | ISO 8601 lower bound for `document_date` |
| `date_to` | string | — | ISO 8601 upper bound for `document_date` |
| `limit` | integer | `20` | Max results to return (hard max: 100) |
| `offset` | integer | `0` | Pagination offset |

**Response 200: `SearchResponse`**

| Field | Type | Description |
|---|---|---|
| `results` | `DocumentSummary[]` | Matching documents |
| `total` | integer | Total matching count (for pagination) |
| `query_expansions` | string[] | Sub-queries used in semantic mode, else empty array |

**`DocumentSummary` fields:**

| Field | Type | Description |
|---|---|---|
| `id` | string | MongoDB document ID |
| `original_filename` | string | — |
| `category` | string | — |
| `tags` | string[] | — |
| `summary` | string | — |
| `document_date` | string \| null | — |
| `document_specific_metadata` | object | Extracted document-specific key-value pairs |
| `ingested_at` | string | ISO 8601 UTC |
| `source` | string | Ingest channel |
| `score` | float \| null | Relevance score (semantic mode only), else null |

---

### GET `/documents/{id}`

Returns the full document record including `ocr_text` and all metadata.

- **200:** `DocumentDetail` — all MongoDB fields
- **404:** Document not found

### GET `/documents/{id}/file`

Returns the original stored file as a binary stream with the correct `Content-Type` header.

### GET `/categories`

Returns all distinct categories with document counts.

**Response:** `{ "categories": [{ "name": "receipt", "count": 42 }, ...] }`

### GET `/tags`

Returns all distinct tags with document counts.

**Response:** `{ "tags": [{ "name": "ikea", "count": 5 }, ...] }`

### GET `/health`

Returns system health including the active backend for each pipeline stage. Used by agents to verify the system is running before executing tests.

**Response 200: `HealthResponse`**

| Field | Values | Description |
|---|---|---|
| `status` | `ok` \| `degraded` \| `error` | Overall health |
| `mongodb` | `connected` \| `error` | MongoDB connectivity |
| `chromadb` | `connected` \| `error` | ChromaDB connectivity |
| `ocr_backend` | `local` \| `cloud` \| `unavailable` | Active OCR inference backend |
| `llm_backend` | `local` \| `cloud` \| `unavailable` | Active LLM structuring backend |
| `embedding_backend` | `local` \| `cloud` \| `unavailable` | Active embedding backend |
| `version` | string | Application version |

---

## 7. Project Structure

```
docvault/
  backend/
    app/
      api/                    # Route handlers — thin, no business logic here
      services/               # Business logic (ingestion, search, pipeline orchestration)
      pipeline/               # OCR, LLM structuring, embedding stage implementations
      inference/
        llm_client.py         # LLMClient — unified abstraction (complete, embed, vision)
        ollama_backend.py     # Ollama implementation
        litellm_backend.py    # LiteLLM implementation
      models/                 # Pydantic schemas — single source of truth for all types
      db/                     # MongoDB and ChromaDB client helpers
      config.py               # Settings loaded from environment variables
      main.py                 # FastAPI app entrypoint
    tests/
      unit/                   # Unit tests per service (all dependencies mocked)
      integration/            # Tests against real DB instances (via docker-compose)
      fixtures/               # Sample documents for testing
    .env.example              # Environment variable template — always keep in sync
  frontend/
    src/
      components/             # Reusable UI components
      pages/                  # Route-level page components
      types/                  # Generated API types (api.ts) — DO NOT edit manually
      hooks/                  # Custom React hooks
      api/                    # API client functions (one file per endpoint group)
    scripts/
      gen-types.sh            # Wrapper around openapi-typescript
  telegram/
    bot.py                    # Polling loop + message handler (documents and text queries)
    scheduler.py              # Cron wrapper
  cli/
    ingest.py                 # CLI ingestion script
  docs/
    SPEC.md                   # This document
    FRONTEND_STYLE.md
    BACKEND_STYLE.md
    VISUAL_GUIDELINES.md
    PIPELINE_SPEC.md
    SEARCH_SPEC.md
    TELEGRAM_SPEC.md
  docker-compose.yml          # MongoDB + ChromaDB local services
  Makefile                    # All developer commands — see Section 9
```

### 7.1 Environment Variables

All configuration is via environment variables loaded from `.env`. `.env.example` must always be kept in sync. Agents must update `.env.example` whenever they add a new variable.

| Variable | Default | Description |
|---|---|---|
| `MONGODB_URI` | `mongodb://localhost:27017` | MongoDB connection string |
| `MONGODB_DB` | `docvault` | Database name |
| `CHROMADB_HOST` | `localhost` | ChromaDB host |
| `CHROMADB_PORT` | `8001` | ChromaDB port |
| `OCR_BACKEND` | `local` | `local` or `cloud` |
| `LLM_BACKEND` | `local` | `local` or `cloud` |
| `EMBEDDING_BACKEND` | `local` | `local` or `cloud` |
| `OCR_MODEL_LOCAL` | — | Ollama model name for OCR/VLM |
| `OCR_MODEL_CLOUD` | — | LiteLLM model string for OCR/VLM (e.g. `gpt-4o`) |
| `LLM_MODEL_LOCAL` | — | Ollama model name for LLM structuring |
| `LLM_MODEL_CLOUD` | — | LiteLLM model string for LLM structuring |
| `EMBEDDING_MODEL_LOCAL` | — | Ollama model name for embedding |
| `EMBEDDING_MODEL_CLOUD` | — | LiteLLM model string for embedding |
| `LITELLM_API_KEY` | — | API key for cloud inference via LiteLLM |
| `LITELLM_API_BASE` | — | Optional custom base URL for LiteLLM |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API base URL |
| `TELEGRAM_BOT_TOKEN` | — | Telegram Bot API token |
| `TELEGRAM_ALLOWED_USER_IDS` | — | Comma-separated list of allowed Telegram user IDs |
| `STORAGE_PATH` | `./storage` | Filesystem path where uploaded files are stored |

---

## 8. Testing Philosophy

> **Everything must be verifiable — by a human starting the frontend or running a script, and by an agent running automated checks autonomously. No feature is complete until it has a corresponding test that an agent can run to verify correct behaviour.**

### 8.1 Human Verification

Every feature must be verifiable by a human through one of:

- Running `make dev` and exercising the feature in the browser
- Running a Makefile command with clear, human-readable pass/fail output (e.g. `make smoke`)
- Running a CLI script and reading its stdout output

For each major feature, a corresponding `make` target must exist that exercises the full flow and prints a clear result.

### 8.2 Agent Self-Verification Loop

Agents must be able to verify their own work without human intervention. The self-verification loop for any implementation task is:

1. Start services and backend: `make services && make dev-backend`
2. Check system health: `make health` — must return `status: ok`
3. Run unit tests for the module: `make test-unit MODULE=<module_name>`
4. Run integration tests: `make test-integration`
5. Run smoke tests: `make smoke`
6. If all pass → implementation is complete
7. If any fail → fix and repeat from step 1

Agents with browser access may additionally run `make dev` and verify behaviour through the UI.

**An agent must not mark a task as done if any test in the relevant module is failing.** If a test needs to change because the spec changed, the agent must update the spec document first, then the test, then the implementation — in that order.

### 8.3 Test Layers

| Layer | What it tests | Run by | Command |
|---|---|---|---|
| Unit | Single service/function, all deps mocked | Agents + CI | `make test-unit` |
| Integration | Services against real MongoDB + ChromaDB | Agents + CI | `make test-integration` |
| Smoke | Full ingestion pipeline with real fixture docs | Agents + CI | `make smoke` |
| E2E | Full flow via browser UI | Humans and agents with browser access | `make dev` |

### 8.4 Fixture Documents

`tests/fixtures/` must contain representative sample documents for pipeline testing. Minimum required at project start:

| File | Purpose |
|---|---|
| `receipt.jpg` | Photo of a store receipt |
| `letter.pdf` | Scanned letter or official correspondence |
| `certificate.pdf` | Certificate or official document |
| `invoice.pdf` | Invoice with line items and a total |

### 8.5 Coverage Requirements

- All Pydantic models: at least one valid-input test and one invalid-input test
- All API endpoints: at least one happy-path test and one error-path test
- `LLMClient`: each stage tested with both `local` and `cloud` backend mocked
- Pipeline stages: each stage tested in isolation with a mocked `LLMClient`
- Search: at least one fulltext and one semantic integration test
- Telegram whitelist: a test confirming a non-whitelisted user ID is rejected with HTTP 403
- Telegram text query: a test confirming a plain-text message is routed to `/search` and the result is returned as a reply

---

## 9. Developer Workflow (Makefile)

The `Makefile` is the canonical interface for both humans and agents. All common tasks must be accessible via `make`.

| Target | Description |
|---|---|
| `make setup` | Install all dependencies (backend + frontend), create `.env` from `.env.example` |
| `make dev` | Start backend, frontend, MongoDB, and ChromaDB in development mode |
| `make dev-backend` | Start only the FastAPI backend with hot reload |
| `make dev-frontend` | Start only the Vite frontend dev server |
| `make services` | Start MongoDB and ChromaDB via docker-compose |
| `make test-unit` | Run all Python unit tests |
| `make test-unit MODULE=x` | Run unit tests for a specific module |
| `make test-integration` | Run integration tests (requires services to be running) |
| `make smoke` | Ingest fixture docs, run search queries, verify expected results |
| `make gen-types` | Regenerate TypeScript types from FastAPI OpenAPI spec |
| `make lint` | Run `ruff` (Python) and `eslint` (TypeScript) |
| `make health` | Call `GET /health` and print result to stdout |
| `make ingest FILE=x` | Ingest a local file via CLI (manual testing shortcut) |
| `make clean` | Remove build artifacts and cached files |

---

## 10. Input Channels

### 10.1 Telegram Bot

The Telegram bot runs as a **separate Python process** — it is not part of the FastAPI process.

- Polls for new messages on a configurable interval (default: 30 seconds)
- Only processes messages from user IDs listed in `TELEGRAM_ALLOWED_USER_IDS`
- Non-whitelisted users receive a standard rejection reply

**When the user sends a document or image:**
- The file is forwarded to `POST /ingest` as multipart with `source=telegram`
- On success: replies with a structured summary — category, tags, summary, detected date, and `document_specific_metadata`
- On error: replies with a human-readable error message including the error code

**When the user sends a plain text message:**
- The message text is treated as a search query
- Forwarded to `GET /search?q=<message>&mode=semantic`
- The bot replies with the top results formatted as a readable list (filename, category, summary, date)
- If no results are found, the bot replies with a clear "nothing found" message

> Full details in `TELEGRAM_SPEC.md`.

### 10.2 Web UI Upload

The web UI presents a file drop zone accepting PDF and common image formats. On upload, the file is sent to `POST /ingest` as multipart form data with `source=webui`. The UI shows a progress indicator during processing and displays the full `IngestResponse` (including `document_specific_metadata`) inline on completion.

### 10.3 CLI Script

`cli/ingest.py` accepts a local file path as a positional argument. It reads the file from disk, base64-encodes it, and sends it to `POST /ingest` as JSON with `source=cli`. It prints the full `IngestResponse` as formatted JSON to stdout. Exit code `0` on success, `1` on error.

```bash
python cli/ingest.py /path/to/document.pdf
```

---

## 11. Analysis Pipeline

The pipeline runs synchronously per document, in strict sequential order. A failure in any stage aborts processing, marks the document `processing_status=error`, and returns the error to the caller. **Partial results are never stored.**

Each stage uses `LLMClient` (see Section 4) and is therefore completely unaware of which underlying backend (Ollama or LiteLLM) is active.

### Stage 1: OCR / VLM

- **PDF input:** extract embedded text using a PDF text extraction library; fall back to image rendering + OCR if embedded text is absent or shorter than 50 characters
- **Image input:** send image bytes to `LLMClient(stage="ocr").vision(image_bytes=...)`
- **Output:** raw extracted text string

> Full details, fallback logic, and model configuration in `PIPELINE_SPEC.md`.

### Stage 2: LLM Structuring

- **Input:** raw OCR text from Stage 1
- Calls `LLMClient(stage="llm_structuring").complete(prompt=..., system=...)` with a structured prompt requesting a strict JSON response
- **Required output fields:** `category`, `tags` (array), `document_date` (ISO 8601 or null), `summary` (1–3 sentences), `language`, `document_specific_metadata` (open key-value object)
- Response is validated against the Pydantic `DocumentStructured` model
- On validation failure: retries once with a corrective prompt before raising an error

> Full details, prompt template, and retry logic in `PIPELINE_SPEC.md`.

### Stage 3: Embedding

- **Input:** `summary` + `tags` (joined) + serialised `document_specific_metadata` values — concatenated into a single string
- Calls `LLMClient(stage="embedding").embed(text=...)`
- Stores the resulting vector in ChromaDB with `chroma_id` as the key and `mongo_id` in metadata
- **Output:** `chroma_id` written back to the MongoDB document

> Full details in `PIPELINE_SPEC.md`.

---

## 12. Frontend

### 12.1 Stack

Agents must search for the latest stable version of each dependency before implementation.

| Concern | Technology |
|---|---|
| Framework | React (latest stable) with TypeScript |
| Build tool | Vite (latest stable) |
| Component library | shadcn/ui (latest stable, Radix UI primitives) |
| Styling | Tailwind CSS (latest stable) |
| Server state | TanStack Query / React Query (latest stable) |
| Routing | React Router (latest stable) |
| API types | Generated from FastAPI OpenAPI spec via `openapi-typescript` (latest stable) |

> Coding conventions, component patterns, and file structure in `FRONTEND_STYLE.md`.
> Visual design tokens, spacing, typography, and color palette in `VISUAL_GUIDELINES.md`.

### 12.2 Pages

| Route | Page | Description |
|---|---|---|
| `/` | Dashboard | Recent documents, quick upload, summary stats |
| `/upload` | Upload | File drop zone with inline `IngestResponse` result display |
| `/search` | Search | Fulltext search with filter sidebar (category, tags, date range) |
| `/chat` | Chat | Natural-language query interface with semantic retrieval |
| `/documents/:id` | Document detail | Full metadata, `document_specific_metadata`, OCR text, link to original file |

### 12.3 Key Constraints

- The frontend **never** talks directly to MongoDB or ChromaDB — all reads and writes go through FastAPI
- API types are **never** defined by hand — always generated via `npm run gen:types`
- The frontend must function without any form of authentication

---

## 13. Open Questions

These items are intentionally deferred. The agent picking up the relevant module must propose a resolution, update this spec, and confirm with the project owner before writing code.

| # | Question | Affects |
|---|---|---|
| 1 | Is the Telegram bot managed as a separate OS process (requires a process manager entry in `make dev`) or as a FastAPI background task? Separate process is recommended for isolation. | `TELEGRAM_SPEC.md`, `Makefile` |
| 2 | What is the behaviour when the same file is uploaded twice (identical `file_hash`)? Options: reject with 409 Conflict, skip silently and return the existing document ID, or store as a new version. | `/ingest` endpoint, `PIPELINE_SPEC.md` |
| 3 | Which specific model names are used for local (Ollama) inference for each pipeline stage? Model names must be chosen, added to `.env.example`, and documented in `PIPELINE_SPEC.md` before pipeline implementation begins. | `PIPELINE_SPEC.md`, `.env.example` |

---

*End of DocVault System Specification v1.1*
