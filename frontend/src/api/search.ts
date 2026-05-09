import { apiFetch } from "./client";

export interface SearchParams {
  q: string;
  mode?: "fulltext" | "semantic";
  category?: string;
  tags?: string;
  date_from?: string;
  date_to?: string;
  limit?: number;
  offset?: number;
}

export async function searchDocuments(params: SearchParams) {
  const qs = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== "") qs.set(k, String(v));
  });
  return apiFetch<Record<string, unknown>>(`/search?${qs.toString()}`);
}

export async function ingestFile(file: File, source = "webui") {
  const form = new FormData();
  form.append("file", file);
  form.append("source", source);
  const res = await fetch("/api/ingest", { method: "POST", body: form });
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${await res.text()}`);
  return res.json();
}
