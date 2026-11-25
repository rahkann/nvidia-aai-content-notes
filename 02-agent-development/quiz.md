# Domain 02 — Practice Quiz: Agent Development

10 scenario-based questions styled after the **NVIDIA-Certified Professional: Agentic AI (NCP-AAI)** exam, covering Objectives `2.1`–`2.6`.

---

### Q1 (Objective 2.1 — Prompt Engineering vs. P-Tuning vs. RAG)
Your agent needs consistent domain-specific classification accuracy across 20 complex enterprise categories. Zero-shot and few-shot prompting hit context-window limits and still plateau at 78% accuracy, while full fine-tuning of a 70B model is too expensive in GPU memory and storage. According to NVIDIA's NeMo customization guidance, what is the best next step?

- A) Increase temperature to 1.0
- B) Use **P-Tuning (Prompt Learning)** or **PEFT (LoRA)** to train lightweight continuous virtual tokens / low-rank adapters while keeping base LLM weights frozen
- C) Switch to a smaller context window
- D) Pre-train a brand-new 70B foundation model from scratch

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
NVIDIA's customization ladder progresses from `Prompt Engineering → P-Tuning (trainable virtual token embeddings with frozen base weights) → PEFT (LoRA/QLoRA) → Full SFT/RLHF`. P-Tuning/LoRA delivers higher domain consistency than manual prompting at a fraction of full fine-tuning compute and storage.
</details>

---

### Q2 (Objective 2.2 — Multimodal RAG Architecture)
An enterprise RAG assistant built on text-only PDF extraction fails completely whenever users ask about revenue trends shown in embedded bar charts and architecture diagrams inside quarterly PDF reports. Following NVIDIA's **LlamaIndex + NIM + Milvus** multimodal RAG blueprint, how should you redesign ingestion?

- A) Convert the entire PDF into a single base64 string and paste it into every user prompt
- B) Use a multimodal ingestion ("Describer") pipeline: extract visual assets, process charts with **DePlot** NIM and images with **NeVA / VLM** NIM into structured text/markdown, embed via **NeMo Retriever NIM**, and index in **Milvus**
- C) Increase chunk overlap from 50 to 500 tokens in the text-only parser
- D) Replace the LLM with a speech-to-text model

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Text-only parsers drop visual content. NVIDIA's multimodal RAG pattern uses Vision-Language NIMs (e.g., **DePlot** for chart-to-table extraction and **NeVA** for image description) to convert visual assets into searchable structured text, embeds them with **NeMo Retriever NIM**, and indexes them in GPU-accelerated **Milvus**.
</details>

---

### Q3 (Objective 2.3 — Tool Safety & Idempotency)
Your support agent has a `create_refund(order_id, amount)` tool wrapped with automatic HTTP retries. During a brief network glitch, the payment gateway processes the refund, but the HTTP response times out—so the agent retries and refunds the customer twice! What architectural safeguard prevents this?

- A) Set `max_retries = 0` for all tools including read-only queries
- B) Pass a deterministic **`idempotency_key`** (e.g., derived from `order_id + refund_request_id`) on every mutating tool call so the downstream API safely deduplicates retries
- C) Ask the LLM in the system prompt not to refund twice
- D) Increase the HTTP timeout to 10 minutes

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Per Azure's Transient Fault / Retry guidance, mutating operations wrapped in retry logic **must** be idempotent using an `idempotency_key` so retries after dropped responses never cause duplicate side effects.
</details>

---

### Q4 (Objective 2.4 — Retry Storms & Jitter)
During a 30-second downstream API brownout, 200 agent worker pods all use exponential backoff (`1s, 2s, 4s, 8s`) without randomness. Every time the API tries to recover, synchronized waves of 200 simultaneous retries knock it offline again. What is this phenomenon and how do you fix it?

- A) Memory leak; restart the pods
- B) **Retry storm (thundering herd)**; add randomized **jitter** to the exponential backoff delay and cap maximum retries
- C) Context window overflow; truncate chat history
- D) Model drift; retrain the LLM

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Synchronized exponential backoff causes a **retry storm / thundering herd**. Adding randomized **jitter** spreads retry attempts across time so the recovering downstream service isn't slammed in lockstep waves.
</details>

---

### Q5 (Objective 2.4 — Circuit Breaker State Transitions)
An external inventory API goes completely offline for 20 minutes. A Circuit Breaker protecting calls to that API trips to **OPEN** after 5 consecutive failures. After its 30-second cooldown expires, what state does the Circuit Breaker enter and what happens next?

- A) It permanently stays `OPEN` until manually restarted
- B) It jumps straight back to `CLOSED` and sends 100% of traffic
- C) It enters **`HALF-OPEN`**, allowing a limited probe request through; if the probe succeeds it resets to `CLOSED`, and if it fails it immediately returns to `OPEN`
- D) It retries the failed request 100 times in a tight loop

<details>
<summary>Answer & Rationale</summary>

**Correct: C**  
The 3-state Circuit Breaker transitions `CLOSED → OPEN` (fail fast) → `HALF-OPEN` (after cooldown, send limited trial probe). Probe success → `CLOSED`; probe failure → immediately back to `OPEN`.
</details>

---

### Q6 (Objective 2.4 — Transient vs. Permanent Faults)
Which HTTP error returned by a custom enterprise tool should **NOT** be retried automatically?

- A) `429 Too Many Requests`
- B) `503 Service Unavailable`
- C) `400 Bad Request` (invalid input schema) or `403 Forbidden` (unauthorized)
- D) `504 Gateway Timeout`

<details>
<summary>Answer & Rationale</summary>

**Correct: C**  
`400` and `403` are **permanent** client/authorization faults—retrying the exact same request will fail every time and waste latency/quota. Return a structured error observation to the agent (for `400` schema self-repair) or escalate immediately (for `403`).
</details>

---

### Q7 (Objective 2.5 — Streaming & Perceived Latency)
Your multi-step agent runs on NVIDIA NIM with `stream=True`, yet end users in the browser still stare at a blank screen for 12 seconds before the entire response suddenly appears all at once. What is the most likely infrastructure cause?

- A) TensorRT-LLM does not support streaming
- B) A reverse proxy / API gateway (e.g., Nginx) is buffering SSE chunks until the response completes, or tool-status events aren't being flushed (`X-Accel-Buffering: no`)
- C) The LLM temperature is set to 0.0
- D) The user's prompt is too short

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Reverse proxies often buffer HTTP responses by default, defeating SSE streaming. Explicitly disable proxy buffering (`X-Accel-Buffering: no`, `Content-Type: text/event-stream`) and stream `status` events during tool execution before final LLM tokens begin.
</details>

---

### Q8 (Objective 2.3 & 2.6 — NVIDIA NeMo Agent Toolkit)
Your engineering team has existing agents written in LangGraph, LlamaIndex, and CrewAI, and needs a unified way to share MCP tools across them, profile exact per-tool latency/token bottlenecks, and run automated regression benchmarks in CI. Which NVIDIA tool is specifically designed for this?

- A) NVIDIA Nsight Compute
- B) **NVIDIA NeMo Agent Toolkit (formerly Agent Intelligence / AIQ Toolkit)**
- C) NVIDIA Audio2Face NIM
- D) NVIDIA CUDA Toolkit

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**NVIDIA NeMo Agent Toolkit (NAT / AIQ)** is NVIDIA's open-source, framework-agnostic library that wraps LangGraph, LlamaIndex, CrewAI, and custom agents in declarative YAML configs with bidirectional **MCP** support, per-tool/per-step **profiling**, and CI **evaluation harnesses**.
</details>

---

### Q9 (Objective 2.2 & Triton Optimization)
You deploy a multimodal embedding + VLM pipeline on **NVIDIA Triton Inference Server** and notice GPU utilization is only 35% under load while you need to find the best combination of `max_batch_size`, `dynamic_batching` queue delay, and `instance_group` count to meet a strict 150ms p95 latency SLA. Which Triton tool automates this configuration sweep?

- A) `nvidia-smi`
- B) **Triton Model Analyzer (`model_analyzer`)** (complemented by `perf_analyzer`)
- C) `docker compose`
- D) `kubectl logs`

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**Triton `model_analyzer`** automatically sweeps combinations of `max_batch_size`, `dynamic_batching`, and `instance_group` counts against target QoS latency/throughput constraints, using `perf_analyzer` under the hood to measure empirical throughput vs. p95/p99 latency.
</details>

---

### Q10 (Objective 2.6 — Refining Decision-Making Strategies)
Offline trace analysis reveals your ReAct agent gets the right final answer 90% of the time, but averages 8 steps per query (optimal is 3) because it repeatedly confuses two similarly named tools (`search_docs` vs. `search_kb`). What is the highest-leverage first fix?

- A) Immediately fine-tune a 70B model using RLHF
- B) Clarify/differentiate the tool docstrings & schemas (or merge overlapping tools), add explicit *"When to use / When NOT to use"* guidance, and re-run the trajectory benchmark
- C) Raise `max_iterations` from 10 to 30
- D) Turn off tool-call tracing so it runs faster

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Error-driven refinement fixes the root cause first: overlapping or ambiguous tool descriptions directly cause tool-selection thrashing. Tightening tool schemas/docstrings (or consolidating overlapping tools) is fast, cheap, and verifiable immediately against the trajectory benchmark.
</details>
