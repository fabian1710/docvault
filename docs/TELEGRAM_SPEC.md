# DocVault — Telegram Bot Specification

**Status:** Draft — must be completed before Telegram bot implementation begins.

**Scope:** Bot setup, cron loop, whitelist enforcement, document handling, text query handling, reply format.

Read in conjunction with `SPEC.md` Section 10.1 (Telegram Bot).

---

## Open questions to resolve before implementation (from SPEC.md Section 13)

- **Q1:** Is the bot a separate OS process (recommended) or a FastAPI background task? Decision needed before Makefile `make dev` target is finalised.

---

## Required sections (to be filled in before implementation)

1. **Bot setup** — how to create a bot via BotFather, environment variable config
2. **Process management** — how the bot is started in `make dev` (subprocess vs systemd vs etc.)
3. **Poll interval** — default and how to configure
4. **Whitelist enforcement** — exact rejection message sent to non-whitelisted users
5. **Document reply format** — exact Telegram message template on successful ingest
6. **Error reply format** — exact Telegram message template on ingest failure
7. **Text query reply format** — exact Telegram message template for search results
8. **No-results reply** — exact message when search returns 0 results
9. **Photo handling** — how Telegram photo messages (vs document messages) are handled
10. **File size limits** — Telegram bot API limits and how to handle oversized files
