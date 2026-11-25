# Domain 06 — Suggested Readings Synthesis

Source-by-source distilled takeaways from the Suggested Reading, NVIDIA Courses, and NVIDIA Data/RAG Stack for **Domain 06: Knowledge Integration, and Data Handling (10% Exam Weight)**, mapped to objectives `6.1`–`6.5`.

---

## Reading 1: How to Make Your LLM More Accurate with RAG and Fine-Tuning (Towards Data Science)
- **Source:** [Towards Data Science](https://towardsdatascience.com/how-to-make-your-llm-more-accurate-with-rag-fine-tuning/)
- **Maps to Objectives:** `6.1`, `6.4`, `6.5`

### Core Rule of Thumb (Exam Favorite!)
> **RAG changes *what* a model knows; Fine-Tuning changes *how* a model behaves.**

| Dimension | RAG | Fine-Tuning | Combined (Best Practice) |
| :--- | :--- | :--- | :--- |
| **Primary Strength** | Dynamic, proprietary, auditable external knowledge | Style, brand tone, strict output formats, domain jargon/SQL syntax | Fine-tune for behavior & format; use RAG for live factual grounding |
| **Data Freshness** | Instant (re-index docs in seconds/minutes) | Slow & costly (retrain model weights) | Real-time retrieval + stable specialized model |
| **Auditability** | High (exact citations & source paper trail) | Low (opaque parametric weights) | Grounded citations in strict executive format |

---

## NVIDIA Courses & Platform Stack Alignment
- **[Building RAG Agents With LLMs (DLI S-FX-15)](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-15+V1)** & **[Adding New Knowledge to LLMs (DLI C-FX-26)](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-26+V1)**
- **NVIDIA NeMo Retriever (`nv-ingest` + Embedding NIM + Rerank NIM)**: End-to-end multimodal PDF/table/chart extraction, dense/sparse embedding, and cross-encoder reranking.
- **NVIDIA cuVS & CAGRA on Milvus**: GPU-accelerated graph-based ANN indexing (`GPU_CAGRA`, `GPU_IVF_PQ`) slashing index build times by 10×–12× over CPU HNSW while delivering sub-50ms search latency.
- **NVIDIA NeMo Curator**: Distributed GPU-accelerated (RAPIDS cuDF + Ray/Dask) data quality filtering (30+ heuristics + classifiers), 3-tier deduplication (**Exact MD5/SHA**, **Fuzzy MinHash-LSH**, **Semantic Embeddings**), **PII Redaction** (Presidio/NER), and **Synthetic Data Generation (SDG)**.
