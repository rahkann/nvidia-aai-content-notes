# Challenge 01: Enterprise Hybrid RAG (RRF + ACL Pre-Filter) & Safe SQL Tool

**Objectives Tested:** `6.1` (Hybrid Retrieval + RRF), `6.2` (ACL Pre-Filtering), `6.3`–`6.4` (Exact/Fuzzy Dedup & Contextual Enrichment), `6.5` (Safe Structured SQL Reasoning)

---

## Your Mission

Complete the **3 production data-engineering TODOs** in `starter/knowledge_pipeline.py`:

1. **`deduplicate_and_enrich` (`Obj 6.3`, `6.4`)**:
   - Drop exact duplicates (by normalized lowercase text SHA-256) AND fuzzy near-duplicates (Jaccard token similarity `>= fuzzy_threshold`, default `0.85`).
   - Enrich each surviving chunk by prepending `"[Doc: {title} | Section: {section}] "` so orphaned pronouns carry parent context.
2. **`hybrid_rrf_retrieve` (`Obj 6.1`, `6.2`)**:
   - **Pre-filter** chunks strictly to those where `user_roles & chunk.allowed_roles` is non-empty (ACL security!).
   - Rank allowed chunks by lexical overlap score (descending) AND by dense cosine similarity (descending), then fuse rankings using **Reciprocal Rank Fusion**: `sum(1.0 / (k + rank))` (1-indexed ranks, `k=60`).
   - Return top `top_k` `(chunk, rrf_score)` tuples descending by `rrf_score`.
3. **`SafeSQLTool.execute` (`Obj 6.5`)**:
   - Strip whitespace/trailing semicolon; reject any query that does not start with `SELECT` or contains forbidden keywords (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `ATTACH`, `PRAGMA`, or an interior `;`) by raising `PermissionError`.
   - If `"LIMIT"` is not present (case-insensitive), append `f" LIMIT {max_rows}"`.
   - Execute against the read-only SQLite connection and return list of row dicts.

---

## How to Test

```bash
LAB_TARGET=starter python3 -m unittest discover -s 06-knowledge-integration-and-data/hands-on/lab-01-hybrid-rag-and-sql-router/tests -v
LAB_TARGET=solution python3 -m unittest discover -s 06-knowledge-integration-and-data/hands-on/lab-01-hybrid-rag-and-sql-router/tests -v
```
