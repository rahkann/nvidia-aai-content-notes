# Domain 06 — Practice Quiz: Knowledge Integration, and Data Handling

10 scenario-based questions styled after the **NVIDIA-Certified Professional: Agentic AI (NCP-AAI)** exam, covering Objectives `6.1`–`6.5`.

---

### Q1 (Objective 6.1 — RAG vs. Fine-Tuning)
An enterprise legal team needs an assistant that (1) always outputs memos in a strict firm-specific executive template and legal tone, AND (2) cites up-to-the-minute regulatory filings updated daily with exact source links. What is the optimal architecture?

- A) Pure fine-tuning retrained every hour
- B) Pure zero-shot prompting with no retrieval
- C) **Combine Fine-Tuning (for strict template/style behavior) with RAG (for daily-updated, auditable factual filings)**
- D) Store all filings in the system prompt

<details>
<summary>Answer & Rationale</summary>

**Correct: C**  
**RAG changes *what* a model knows** (live, auditable external knowledge); **Fine-Tuning changes *how* a model behaves** (strict formatting, tone, domain style). Combining both solves both requirements cleanly.
</details>

---

### Q2 (Objective 6.1 — Hybrid Search & RRF)
Your dense vector RAG system handles conceptual questions well, but fails whenever technicians search for exact hardware error codes like `NVRM-XID-79` or part numbers like `P/N 900-2G133`. How should you upgrade the retriever?

- A) Increase LLM temperature to 0.8
- B) Implement **Hybrid Search** combining **Dense Embeddings + Sparse Lexical Search (BM25)** fused via **Reciprocal Rank Fusion (RRF)**, followed by a **NeMo Retriever Rerank NIM**
- C) Remove all numbers from documents during preprocessing
- D) Use a smaller chunk overlap

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Dense embeddings struggle with rare exact alphanumeric codes, whereas BM25 excels at exact term matching. **Hybrid Search + RRF** combines both without incompatible score-scaling issues, and a cross-encoder reranker sharpens top-$n$ precision.
</details>

---

### Q3 (Objective 6.2 — NVIDIA cuVS & CAGRA)
Your Milvus vector database stores 20 million document embeddings. Rebuilding CPU-based **HNSW** indexes takes hours during ingestion updates and consumes massive RAM. Which NVIDIA-accelerated index type in Milvus directly accelerates graph index builds by 10×–12× while maintaining sub-50ms high-recall search?

- A) Brute-force `FLAT` on CPU
- B) **`GPU_CAGRA`** (powered by **NVIDIA cuVS**)
- C) Full-table SQL `LIKE` scan
- D) Unindexed CSV files

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**NVIDIA cuVS `GPU_CAGRA`** is a GPU-native graph-based ANN algorithm integrated into Milvus that accelerates index construction by ~10×–12× over CPU HNSW while delivering ultra-low latency and high recall.
</details>

---

### Q4 (Objective 6.2 — Pre-Filtering vs. Post-Filtering)
In a multi-tenant RAG system, users from a small department (`dept="actuarial"`, 0.5% of corpus) frequently receive **zero** retrieved documents even though relevant actuarial PDFs exist in the index. Why is this happening?

- A) The embedding model doesn't support English
- B) The vector DB is using **post-filtering** (fetching global `top_k=5` first, then discarding non-actuarial chunks); switch to **pre-filtering** (or dedicated department/tenant partitions)
- C) Cosine similarity cannot return positive numbers
- D) The LLM context window is too large

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**Post-filtering** applies metadata/ACL filters *after* global ANN search, often yielding 0 results for small slices. **Pre-filtering** restricts the candidate space before/during ANN traversal so `top_k` valid matches are returned reliably.
</details>

---

### Q5 (Objective 6.3 — Enterprise PDF & Table ETL)
Financial analysts complain that your RAG agent frequently misreads numbers from multi-column earnings tables inside quarterly PDFs. Inspecting chunks reveals a fixed 500-character splitter sliced table rows away from their column headers. What is the best fix?

- A) Increase chunk overlap to 50 characters
- B) Use **layout-aware multimodal extraction** (e.g., **NVIDIA `nv-ingest`**) to extract intact tables as Markdown/HTML with headers preserved and attach document/section metadata
- C) Strip all tables out of the PDFs
- D) Raise `top_k` to 50

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Fixed-character chunkers destroy tabular structure. Layout-aware extraction (`nv-ingest` / NeMo Retriever Extraction) preserves table structure and column headers intact.
</details>

---

### Q6 (Objective 6.4 — 3-Tier Deduplication in NeMo Curator)
During RAG retrieval, 4 of the top-5 returned chunks are slightly edited email drafts of the exact same policy announcement, crowding out other relevant documents. Which **NeMo Curator** deduplication stage specifically eliminates near-duplicate drafts?

- A) Exact MD5 hashing only
- B) **Fuzzy / Near-Duplicate Deduplication using GPU-accelerated MinHash-LSH** (complemented by Exact and Semantic dedup)
- C) Random sampling
- D) Lowercasing all text

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Exact hashing only catches byte-identical files. **Fuzzy deduplication via MinHash-LSH** (accelerated on GPUs via RAPIDS cuDF in NeMo Curator) catches slightly edited near-duplicates like email threads and syndicated drafts.
</details>

---

### Q7 (Objective 6.4 — Contextual Chunk Enrichment)
A chunk extracted from page 14 of a manual reads: *"It must be replaced every 6,000 hours under high load."* Because the product name (`Turbine X-400`) only appeared in the section heading on page 12, vector search never retrieves this chunk when users ask *"When do I replace the Turbine X-400?"*. What preprocessing technique solves this?

- A) Delete all pronouns from the manual
- B) **Contextual Chunk Enrichment** (prepending document title + section hierarchy / entity header to every chunk before embedding) and/or **Parent-Child retrieval**
- C) Lower temperature to 0.0
- D) Use L2 distance instead of cosine

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Prepending hierarchical context (`Document > Section > Entity`) to each chunk before embedding anchors orphaned pronouns and dramatically boosts retrieval recall.
</details>

---

### Q8 (Objective 6.5 — Structured vs. Unstructured Routing)
A user asks: *"What was our exact total revenue across all Enterprise accounts in Germany last quarter, and what discount tier do they qualify for under our 2026 partner handbook?"* Why does pure vector RAG fail here, and how should the agent answer?

- A) Vector RAG cannot perform exact numerical aggregations across all rows; route the revenue sum to a **read-only Structured SQL / Analytics tool**, retrieve discount rules via **Hybrid RAG** over the handbook, and fuse both in synthesis
- B) Embed every single SQL database row into the vector DB and set `top_k=10`
- C) Fine-tune the LLM on last quarter's CSV export
- D) Refuse to answer numerical questions

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
Top-$k$ vector RAG cannot compute exact sums/counts across an entire database. Combining a **read-only SQL/API tool** for live structured aggregations with **Hybrid RAG** for unstructured policy docs produces accurate, auditable answers.
</details>

---

### Q9 (Objective 6.5 — Safe Text-to-SQL Guardrails)
You give an agent a Text-to-SQL tool connected to your production PostgreSQL analytics database. Which combination of safeguards is **mandatory** before going live?

- A) Give the agent `SUPERUSER` credentials and trust the system prompt
- B) **Read-only DB role**, **SQL AST allowlist (`SELECT` only)**, **automatic `LIMIT` + statement timeout**, pruned table schemas, and bounded error self-repair
- C) Disable SQL error messages so the agent never sees failures
- D) Allow `DELETE` statements only on weekends

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Never rely solely on prompt instructions for database safety—enforce defense-in-depth with read-only DB credentials, `SELECT`-only AST validation, `LIMIT`/timeout caps, and pruned schemas.
</details>

---

### Q10 (Objective 6.3 — ETL Sync & Deletion Hygiene)
HR deletes an outdated severance policy from SharePoint, yet 3 days later the company RAG assistant still quotes the deleted policy to an employee. What was missing from the ETL pipeline?

- A) A larger LLM
- B) **Incremental sync with content hashing & hard-delete propagation** (mapping `source_doc_id → chunk_ids` so source deletions/ACL revocations immediately purge derived vector chunks)
- C) Higher chunk overlap
- D) GPU time-slicing

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Enterprise ETL must track `source_doc_id` lineage and propagate deletions, updates, and ACL changes atomically into the vector index so revoked or deleted documents never linger as "ghost chunks".
</details>
