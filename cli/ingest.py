#!/usr/bin/env python3
"""
DocVault CLI ingestion script.

Usage:
    python cli/ingest.py /path/to/document.pdf

Exit codes: 0 on success, 1 on error.
"""
import base64
import json
import mimetypes
import sys
from pathlib import Path

import httpx

BACKEND_URL = "http://localhost:8000"


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python cli/ingest.py <file_path>", file=sys.stderr)
        return 1

    file_path = Path(sys.argv[1])
    if not file_path.exists():
        print(f"Error: file not found: {file_path}", file=sys.stderr)
        return 1

    mime_type, _ = mimetypes.guess_type(str(file_path))
    if not mime_type:
        print(f"Error: could not detect MIME type for {file_path}", file=sys.stderr)
        return 1

    file_bytes = file_path.read_bytes()
    payload = {
        "file_base64": base64.b64encode(file_bytes).decode(),
        "filename": file_path.name,
        "mime_type": mime_type,
        "source": "cli",
    }

    try:
        response = httpx.post(f"{BACKEND_URL}/ingest/json", json=payload, timeout=120)
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        print(f"Error {exc.response.status_code}: {exc.response.text}", file=sys.stderr)
        return 1
    except httpx.RequestError as exc:
        print(f"Connection error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(response.json(), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
