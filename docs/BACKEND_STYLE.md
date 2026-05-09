# DocVault — Backend Style Guide

**Status:** Draft — must be completed before backend implementation begins.

**Scope:** Python/FastAPI coding conventions, service layer patterns, error handling, dependency injection.

---

## Required sections (to be filled in before implementation)

1. **Module layout** — how route handlers, services, and pipeline stages are organised
2. **Dependency injection** — FastAPI `Depends()` patterns for DB clients and settings
3. **Error handling** — how errors propagate from pipeline → service → router → HTTP response
4. **Async conventions** — when to use `async def` vs `def`; motor async patterns
5. **Pydantic usage** — model validation patterns, `model_validate`, `model_dump`
6. **Logging** — log format, what to log at each level
7. **Testing conventions** — fixture patterns, async test setup, mocking strategy
8. **Code style** — ruff config, import ordering, docstring policy
