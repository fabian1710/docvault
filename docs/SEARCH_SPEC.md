# DocVault — Search Specification

**Status:** Draft — must be completed before search implementation begins.

**Scope:** Fulltext search (MongoDB), semantic search (ChromaDB + LLM query decomposition), ranking.

Read in conjunction with `SPEC.md` Section 3.4 (Retrieval Flow) and Section 6 (GET /search).

---

## Required sections (to be filled in before implementation)

### Fulltext Search

1. **MongoDB text index configuration** — which fields are indexed, weights
2. **Filter logic** — exact MongoDB query construction for category, tags, date range
3. **Pagination** — skip/limit behaviour, cursor vs offset

### Semantic Search

1. **Query decomposition** — LLM prompt for expanding a natural-language query into sub-queries
2. **Sub-query embedding** — how each sub-query is embedded
3. **ChromaDB query** — `n_results`, pre-filters (category, date range)
4. **Result merging** — how results from multiple sub-queries are deduplicated and ranked
5. **MongoDB hydration** — how ChromaDB document IDs map back to MongoDB records

### Ranking

1. **Fulltext score** — MongoDB `textScore` usage
2. **Semantic score** — ChromaDB distance → score conversion
3. **Final sort** — how results are ordered for each mode
