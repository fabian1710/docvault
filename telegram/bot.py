"""
DocVault Telegram bot.

Polls Telegram for new messages on a configurable interval.
- Document/photo messages → POST /ingest (multipart)
- Text messages          → GET /search?mode=semantic → reply with results

See TELEGRAM_SPEC.md for full behaviour and reply format spec.
"""
import io
import logging
import os
import time
from typing import Optional

import httpx

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

BACKEND_URL = os.getenv("DOCVAULT_BACKEND_URL", "http://localhost:8000")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
POLL_INTERVAL = int(os.getenv("TELEGRAM_POLL_INTERVAL", "30"))
TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"

_last_update_id: Optional[int] = None


def get_updates(offset: Optional[int] = None, timeout: int = 25) -> list[dict]:
    params: dict = {"timeout": timeout}
    if offset is not None:
        params["offset"] = offset
    resp = httpx.get(f"{TELEGRAM_API}/getUpdates", params=params, timeout=timeout + 5)
    resp.raise_for_status()
    return resp.json().get("result", [])


def send_message(chat_id: int, text: str) -> None:
    httpx.post(
        f"{TELEGRAM_API}/sendMessage",
        json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"},
        timeout=10,
    )


def handle_document(update: dict) -> None:
    message = update.get("message", {})
    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    doc = message.get("document") or (message.get("photo") or [{}])[-1]
    file_id = doc.get("file_id") or doc.get("file_id")
    filename = doc.get("file_name", "upload")
    mime_type = doc.get("mime_type", "application/octet-stream")

    # Download file from Telegram
    file_info = httpx.get(f"{TELEGRAM_API}/getFile", params={"file_id": file_id}).json()
    file_path = file_info["result"]["file_path"]
    file_bytes = httpx.get(f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}").content

    resp = httpx.post(
        f"{BACKEND_URL}/ingest",
        files={"file": (filename, io.BytesIO(file_bytes), mime_type)},
        data={"source": "telegram", "telegram_user_id": str(user_id)},
        timeout=120,
    )

    if resp.status_code == 403:
        send_message(chat_id, "Sorry, you are not authorised to use DocVault.")
        return

    if resp.status_code != 200:
        send_message(chat_id, f"Error ingesting document: {resp.status_code}\n{resp.text[:200]}")
        return

    data = resp.json()
    reply = (
        f"*Document stored* ✓\n"
        f"*Category:* {data.get('category', '—')}\n"
        f"*Date:* {data.get('document_date') or '—'}\n"
        f"*Summary:* {data.get('summary', '—')}\n"
        f"*Tags:* {', '.join(data.get('tags', [])) or '—'}"
    )
    send_message(chat_id, reply)


def handle_text(update: dict) -> None:
    message = update.get("message", {})
    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    text = message.get("text", "").strip()

    resp = httpx.get(
        f"{BACKEND_URL}/search",
        params={"q": text, "mode": "semantic", "limit": 5},
        timeout=30,
    )

    if resp.status_code != 200:
        send_message(chat_id, f"Search error: {resp.text[:200]}")
        return

    data = resp.json()
    results = data.get("results", [])
    if not results:
        send_message(chat_id, "No documents found for your query.")
        return

    lines = [f"*Found {data['total']} result(s):*"]
    for r in results:
        lines.append(
            f"\n📄 *{r['original_filename']}*\n"
            f"  Category: {r['category']} | Date: {r.get('document_date') or '—'}\n"
            f"  {r['summary']}"
        )
    send_message(chat_id, "\n".join(lines))


def process_update(update: dict) -> None:
    message = update.get("message", {})
    if not message:
        return

    if "document" in message or "photo" in message:
        handle_document(update)
    elif "text" in message:
        handle_text(update)


def run() -> None:
    global _last_update_id
    log.info("DocVault Telegram bot starting. Poll interval: %ds", POLL_INTERVAL)
    if not BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not set")

    while True:
        try:
            updates = get_updates(offset=_last_update_id)
            for update in updates:
                process_update(update)
                _last_update_id = update["update_id"] + 1
        except Exception as exc:
            log.error("Error in polling loop: %s", exc)

        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    run()
