# Domain 06 — Practice Quiz: Knowledge Integration, and Data Handling

17 scenario-based questions styled after the **NVIDIA-Certified Professional: Agentic AI (NCP-AAI)** exam, covering Objectives `6.1`–`6.5`.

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

---

### Q11 (Objective 6.1 — Multi-Chunk Synthesis in RAG)
An industrial robotics manufacturer is building a RAG troubleshooting assistant that pulls multiple maintenance-manual excerpts for each field technician query. Which strategy is most effective for synthesizing those retrieved chunks into a single coherent answer?

- A) Discard any chunk that appears inconsistent with the others before passing context to the LLM.
- B) Have the LLM identify the most salient sentences within each retrieved chunk and synthesize them into a unified response.
- C) Require human editors to manually pick the most relevant sentences from each chunk and paste them into the prompt.
- D) Concatenate the raw text of every retrieved chunk sequentially and return that combined block directly as the answer.

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Letting the **LLM identify and synthesize the key sentences across retrieved chunks** enables it to weigh relevance in context, reconcile complementary or conflicting evidence, and produce a clear, unified answer.

- **A (Incorrect):** Dropping inconsistent chunks prematurely can strip away important edge cases or caveats that the LLM should reason over.
- **C (Incorrect):** Manual sentence curation cannot scale in real-time production systems and defeats automated reasoning.
- **D (Incorrect):** Raw concatenation dumps redundant, unfiltered text onto the user instead of synthesizing a coherent response.
</details>

---

### Q12 (Objective 6.1 & 6.3 — Event-Driven Microservice RAG Architecture for Freshness & Low Latency)
A financial market-research platform is architecting a RAG assistant over continuously arriving earnings transcripts and analyst briefs, where both rapid data freshness and low query latency are critical. Which architectural choice is most important to meet these goals?

- A) Build a single monolithic service that handles document ingestion, retrieval, and LLM generation together to simplify debugging and keep performance uniform.
- B) Use a synchronous, blocking design in which the LLM watches the database for changes and pulls the full corpus on every incoming query.
- C) Store all records in a single centralized database queried via synchronous polling whenever the LLM needs updated facts.
- D) Adopt a loosely coupled, event-driven microservice architecture with independent services dedicated to data indexing, retrieval, and LLM prompting.

<details>
<summary>Answer & Rationale</summary>

**Correct: D**  
A **loosely coupled, event-driven microservice architecture** separates ingestion/indexing, retrieval, and LLM prompting — allowing newly arrived documents to be indexed asynchronously in near real time while each stage scales independently for low query latency.

- **A (Incorrect):** A monolithic service couples scaling bottlenecks across ingestion, vector search, and LLM generation.
- **B (Incorrect):** Pulling the entire dataset synchronously on every prompt is computationally infeasible at scale.
- **C (Incorrect):** Synchronous polling against a single database blocks inference requests and creates severe latency bottlenecks under load.
</details>

---

### Q13 (Objective 6.1 — Dedicated Retrieval Microservice for Vector DB Bottlenecks)
Telemetry from an enterprise telecommunications support RAG platform reveals high P95 latency during the retrieval stage—specifically, time spent querying the vector database under peak ticket volume. Which optimization best aligns with microservice architecture principles?

- A) Add a "cache-and-check" shortcut that immediately returns the first matching chunk from the vector store regardless of relevance score.
- B) Swap in a larger LLM, since higher parameter capacity automatically speeds up end-to-end RAG response times.
- C) Extract a dedicated retrieval microservice responsible solely for querying the vector database and returning relevant chunks.
- D) Shorten the LLM system prompt to reduce generation compute and eliminate the vector database latency.

<details>
<summary>Answer & Rationale</summary>

**Correct: C**  
Isolating vector search into a **dedicated retrieval microservice** decouples the bottleneck from LLM generation so the retrieval tier can be independently scaled, cached, tuned, and profiled.

- **A (Incorrect):** Returning the first chunk without relevance checks severely degrades answer quality and grounding.
- **B & D (Incorrect):** Changing LLM size or prompt length affects generation latency, not the vector database lookup bottleneck.
</details>

---

### Q14 (Objective 6.1 — Query Expansion with Clarifying Keywords & Synonyms)
An AI engineer is tuning retrieval quality for a biomedical literature RAG assistant where clinicians often enter brief or colloquial symptom phrases that miss formal terminology in indexed papers. Which technique is most likely to improve the relevance and coverage of retrieved chunks?

- A) Expand the original query with clarifying keywords and domain synonyms to broaden retrieval coverage.
- B) Truncate longer user queries so they consume fewer tokens inside the LLM context window.
- C) Reduce the search to a single ultra-specific keyword to force exact matches.
- D) Pass the raw, unmodified user query directly to the retriever without preprocessing.

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
**Query expansion** — augmenting the original query with clarifying keywords and synonyms — bridges vocabulary gaps between user phrasing and indexed documents, improving recall while preserving relevance.

- **B (Incorrect):** Truncating queries removes disambiguating details needed for accurate vector or lexical matching.
- **C (Incorrect):** Relying on a single keyword is overly brittle and misses relevant documents phrased with different terms.
- **D (Incorrect):** Leaving queries unmodified does nothing to resolve query-document vocabulary mismatch.
</details>

---

### Q15 (Objective 6.1 — Primary Goal of RAG Fusion)
An AI architect is evaluating **RAG Fusion** for an enterprise engineering knowledge assistant. What is RAG Fusion primarily intended to achieve?

- A) Provisioning a separate standalone database dedicated exclusively to storing retrieved chunks.
- B) Reducing reliance on external retrieval so the LLM answers primarily from its parametric weights.
- C) Blending evidence from multiple retrieved chunks into a single coherent response generated by the LLM.
- D) Automatically translating and unifying multilingual retrieved chunks into one target language.

<details>
<summary>Answer & Rationale</summary>

**Correct: C**  
**RAG Fusion** is designed to combine and blend evidence across **multiple retrieved chunks** into a single coherent LLM-generated answer, strengthening multi-passage synthesis rather than replacing retrieval.

- **A, B, D (Incorrect):** RAG Fusion does not create a separate chunk database, eliminate retrieval in favor of parametric weights, or perform automatic multilingual translation.
</details>

---

### Q16 (Objective 6.1 & 6.2 — Real-Time Retrieval Over Large Document Collections & Client DBs)
A commercial insurance underwriting firm is building an AI agent that must pull real-time policy endorsements from large unstructured document archives alongside live policyholder databases while maintaining high retrieval speed, accuracy, and data quality. Which approach best supports effective knowledge integration and data handling?

- A) Rely solely on traditional relational databases since they require no specialized retrieval mechanisms for unstructured text queries.
- B) Connect client data sources directly without validation, assuming upstream systems already enforce full data quality checks and augmentation.
- C) Depend purely on pre-trained model weights instead of integrating external knowledge sources at inference time.
- D) Implement Retrieval-Augmented Generation (RAG) pipelines paired with vector databases to enable fast semantic access to relevant external information.

<details>
<summary>Answer & Rationale</summary>

**Correct: D**  
**RAG pipelines paired with vector databases** deliver fast, real-time semantic retrieval across large unstructured archives and live client records while allowing ingestion, data-quality validation, retrieval, and generation to be refreshed and monitored independently.

- **A (Incorrect):** Traditional relational databases excel at structured SQL queries but cannot perform semantic similarity search over large unstructured document corpora.
- **B (Incorrect):** Production pipelines must validate and cleanse upstream client data rather than assuming external sources are clean.
- **C (Incorrect):** Pre-trained weights are static after training and cannot reflect live policyholder records or newly issued endorsements.
</details>

---

### Q17 (Objective 6.1 — Up-to-Date Company Documents & Policies)
A university administration is deploying an AI campus policy assistant that must always reflect frequently revised academic calendars, grant rules, and faculty handbooks. Which approach is best?

- A) Fine-tune the LLM from scratch or via LoRA every time a policy document is updated.
- B) Use Retrieval-Augmented Generation (RAG) backed by a vector database.
- C) Raise the LLM sampling temperature so the model recalls more policy details.
- D) Embed the full text of all university handbooks permanently inside the model weights.

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**RAG backed by a vector database** retrieves the latest institutional policies dynamically at query time without triggering costly retraining cycles whenever a handbook changes.

- **A & D (Incorrect):** Retraining on every edit is slow and expensive, and knowledge baked into static weights quickly becomes stale post-deployment.
- **C (Incorrect):** Sampling temperature adjusts output randomness, not factual recall of external documents.
</details>
