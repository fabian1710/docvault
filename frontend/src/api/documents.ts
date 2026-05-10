// Types here are placeholders until `npm run gen:types` generates src/types/api.ts
// from the live FastAPI OpenAPI spec.

import { apiFetch, BASE_URL } from "./client";

export async function ingestDocument(file: File) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("source", "webui");

  const res = await fetch(`${BASE_URL}/ingest`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`HTTP ${res.status}: ${text}`);
  }

  return res.json() as Promise<Record<string, unknown>>;
}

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
