.PHONY: setup dev dev-backend dev-frontend services test-unit test-integration smoke gen-types lint health ingest clean

BACKEND_DIR := backend
FRONTEND_DIR := frontend
BACKEND_URL  := http://localhost:8000

# ── Setup ────────────────────────────────────────────────────────────────────

setup:
	@echo "→ Installing backend dependencies..."
	cd $(BACKEND_DIR) && pip install -r requirements.txt
	@echo "→ Installing frontend dependencies..."
	cd $(FRONTEND_DIR) && npm install
	@echo "→ Creating .env from .env.example..."
	@[ -f $(BACKEND_DIR)/.env ] || cp $(BACKEND_DIR)/.env.example $(BACKEND_DIR)/.env
	@echo "✓ Setup complete. Edit backend/.env before running."

# ── Dev servers ──────────────────────────────────────────────────────────────

dev: services
	@echo "→ Starting backend + frontend..."
	$(MAKE) dev-backend &
	$(MAKE) dev-frontend

dev-backend:
	@echo "→ Starting FastAPI backend..."
	cd $(BACKEND_DIR) && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	@echo "→ Starting Vite frontend..."
	cd $(FRONTEND_DIR) && npm run dev

services:
	@echo "→ Starting MongoDB and ChromaDB..."
	docker compose up -d
	@echo "→ Waiting for services to be healthy..."
	@sleep 5
	@echo "✓ Services started."

# ── Testing ──────────────────────────────────────────────────────────────────

test-unit:
ifdef MODULE
	cd $(BACKEND_DIR) && python -m pytest tests/unit/$(MODULE) -v
else
	cd $(BACKEND_DIR) && python -m pytest tests/unit/ -v
endif

test-integration:
	cd $(BACKEND_DIR) && python -m pytest tests/integration/ -v

smoke:
	@echo "→ Running smoke tests (ingesting fixtures + search check)..."
	cd $(BACKEND_DIR) && python -m pytest tests/smoke/ -v

# ── Code generation ──────────────────────────────────────────────────────────

gen-types:
	@echo "→ Generating TypeScript types from FastAPI OpenAPI spec..."
	cd $(FRONTEND_DIR) && npm run gen:types
	@echo "✓ Types written to frontend/src/types/api.ts"

# ── Linting ──────────────────────────────────────────────────────────────────

lint:
	@echo "→ Linting Python..."
	cd $(BACKEND_DIR) && ruff check .
	@echo "→ Linting TypeScript..."
	cd $(FRONTEND_DIR) && npm run lint

# ── Utilities ────────────────────────────────────────────────────────────────

health:
	@echo "→ Checking system health..."
	@curl -s $(BACKEND_URL)/health | python3 -m json.tool

ingest:
ifndef FILE
	$(error FILE is required. Usage: make ingest FILE=/path/to/document.pdf)
endif
	python cli/ingest.py $(FILE)

clean:
	@echo "→ Removing build artifacts..."
	find $(BACKEND_DIR) -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find $(BACKEND_DIR) -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find $(BACKEND_DIR) -type d -name .ruff_cache  -exec rm -rf {} + 2>/dev/null || true
	rm -rf $(FRONTEND_DIR)/dist $(FRONTEND_DIR)/node_modules/.vite 2>/dev/null || true
	@echo "✓ Clean complete."
