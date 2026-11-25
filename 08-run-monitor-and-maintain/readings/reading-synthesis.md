# Domain 08 — Suggested Readings Synthesis

Source-by-source distilled takeaways from all 9 Suggested Readings in **Domain 08: Run, Monitor, and Maintain (7% Exam Weight)**, mapped to objectives `8.1`–`8.5`.

---

## Reading 1: A Guide to Monitoring Machine Learning Models in Production (NVIDIA Technical Blog) & Data Quality Monitoring (TDS)
- **Sources:**
  - [NVIDIA Blog — Monitoring ML in Production](https://developer.nvidia.com/blog/a-guide-to-monitoring-machine-learning-models-in-production)
  - [Towards Data Science — Data Quality & Integrity](https://towardsdatascience.com/monitoring-machine-learning-models-in-production-how-to-track-data-quality-and-integrity-391435c8a299/)
- **Maps to Objectives:** `8.1`, `8.2`, `8.4`, `8.5`

### Key Takeaways
1. **Functional vs. Operational Monitoring**:
   - *Functional*: Input data quality, drift, retrieval relevance, faithfulness, hallucination/tool accuracy.
   - *Operational*: Latency (TTFT/ITL/p95), RPS, error rate, GPU/CPU memory, DCGM hardware health, token cost.
2. **Data Drift vs. Concept Drift**:
   - **Data Drift (Covariate Shift)**: Distribution of inputs $P(X)$ shifts (e.g., new user topics, longer prompts). Detectable *without* labels.
   - **Concept Drift**: Functional relationship $P(Y|X)$ changes even when $P(X)$ looks stable (e.g., new fraud pattern or policy change). Harder—requires delayed ground truth or human SME audits.
3. **Statistical Drift Tests**:
   - **PSI (Population Stability Index)**: $\sum (A\% - E\%) \ln(A\% / E\%)$. Thresholds: **`< 0.1`** stable, **`0.1–0.25`** moderate (investigate), **`> 0.25`** significant drift (trigger retrain/update!).
   - **Kolmogorov-Smirnov (KS) Test**: Non-parametric max distance $D$ between reference & live CDFs (sensitive to tail shifts; $p < 0.05$ flags drift).

---

## Reading 2: Troubleshooting — NVIDIA TensorRT-LLM
- **Source:** [TensorRT-LLM Troubleshooting Docs](https://nvidia.github.io/TensorRT-LLM/reference/troubleshooting.html)
- **Maps to Objectives:** `8.2`, `8.5`

### Key Production Failure Playbook
1. **KV-Cache / CUDA OOM**: Lower `--gpu_memory_utilization` / KV-cache fraction (leave 10–15% headroom for activations), reduce `--max-batch-size`, or enable **chunked prefill**.
2. **Engine Version / GPU Architecture Mismatch**: `.engine` files are tied to exact GPU arch (Ampere vs. Hopper vs. Blackwell), CUDA, and TRT-LLM version—always rebuild inside the matching runtime container.
3. **CUDA Execution / Graph Faults**: Disable CUDA graphs to isolate tracebacks; use `CUDA_LAUNCH_BLOCKING=1` *only* for debugging (severe perf hit).
4. **Multi-GPU NCCL Hangs**: Usually caused by small `/dev/shm` (`--shm-size=16g`), broken PCIe P2P, or mismatched nodes. Diagnose with `NCCL_DEBUG=INFO` and `NCCL_DEBUG_SUBSYS=INIT,COLL`.

---

## Readings 3–7: LangChain Tracing, Structured Outputs, Portkey Gateway, LangSmith Rate Limiting, Time-Weighted Retriever & IBM Agent Eval
- **Sources:** [LangChain Tracing](https://python.langchain.com/docs/concepts/tracing/) · [Structured Outputs](https://python.langchain.com/docs/concepts/structured_outputs/) · [Portkey Logging](https://python.langchain.com/docs/integrations/providers/portkey/logging_tracing_portkey/) · [LangSmith Rate Limiting](https://docs.smith.langchain.com/evaluation/how_to_guides/rate_limiting) · [IBM Agent Eval](https://www.ibm.com/think/topics/ai-agent-evaluation)
- **Maps to Objectives:** `8.1`, `8.2`, `8.3`, `8.4`, `8.5`

### Key Takeaways
- **Observability Hierarchy**: `Project` → `Trace` (end-to-end request) → `Run / Span` (LLM call, retriever, tool call) → `Feedback` (ratings, judge scores) → `Annotation Queues` (human review).
- **LLM Gateway Control Plane (Portkey / API Gateway)**: Centralizes rate limiting (RPM/TPM), token budgets, unified logging, automatic retries, and multi-provider fallbacks.
- **Rate-Limited Online/Offline Evals**: Configure `max_concurrency` and exponential backoff in evaluation runners (LangSmith / `nat eval`) so benchmark suites don't trigger `HTTP 429` throttling on production NIMs.
