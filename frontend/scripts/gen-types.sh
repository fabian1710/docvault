#!/usr/bin/env bash
# Regenerate TypeScript types from the live FastAPI OpenAPI spec.
# Run this after any Pydantic model change in the backend.
set -euo pipefail

cd "$(dirname "$0")/.."
npx openapi-typescript http://localhost:8000/openapi.json -o src/types/api.ts
echo "Types written to src/types/api.ts"
