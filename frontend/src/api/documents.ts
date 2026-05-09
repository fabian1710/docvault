// Types here are placeholders until `npm run gen:types` generates src/types/api.ts
// from the live FastAPI OpenAPI spec.

import { apiFetch } from "./client";

export async function getDocument(id: string) {
  return apiFetch<Record<string, unknown>>(`/documents/${id}`);
}

export function getDocumentFileUrl(id: string): string {
  return `/api/documents/${id}/file`;
}

export async function getCategories() {
  return apiFetch<{ categories: { name: string; count: number }[] }>("/categories");
}

export async function getTags() {
  return apiFetch<{ tags: { name: string; count: number }[] }>("/tags");
}
