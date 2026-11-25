# Domain 02 — Suggested Readings Synthesis

Source-by-source distilled takeaways from all 8 Suggested Readings in **Domain 02: Agent Development (15% Exam Weight)**, tagged with the exam sub-objectives (`2.1`–`2.6`) each reading informs.

---

## Reading 1: Optimization — NVIDIA Triton Inference Server
- **Source:** [NVIDIA Triton Docs — Optimization](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/optimization.html)
- **Maps to Objectives:** `2.2`, `2.5`, `2.6`

### Key Architectural Takeaways
1. **Dynamic Batching**: Triton automatically combines concurrent stateless requests into a single GPU batch (`dynamic_batching { max_queue_delay_microseconds: 100 }`), maximizing GPU throughput with bounded queuing delay.
2. **Concurrent Model Execution**: Run multiple models or multiple instances of the same model on a single GPU via `instance_group` (`count: 2, kind: KIND_GPU`) to saturate GPU compute during preprocessing/IO gaps.
3. **Performance Analyzer (`perf_analyzer`)**: Generates synthetic client concurrency sweeps to chart **Throughput (inferences/sec) vs. p95/p99 Latency** and pinpoint compute, memory-bandwidth, or queuing bottlenecks.
4. **Model Analyzer (`model_analyzer`)**: Automates hyperparameter sweeps across `max_batch_size`, `dynamic_batching` delays, and `instance_group` counts against target QoS latency/throughput budgets.

---

## Reading 2: NVIDIA Agent Intelligence Toolkit (NeMo Agent Toolkit) Overview
- **Source:** [NVIDIA Docs — AIQ / NeMo Agent Toolkit](https://docs.nvidia.com/aiqtoolkit/latest/index.html)
- **Maps to Objectives:** `2.1`, `2.3`, `2.5`, `2.6`

### Key Architectural Takeaways
1. **Framework-Agnostic Conductor**: Unifies components built across LangChain/LangGraph, LlamaIndex, CrewAI, Semantic Kernel, and custom Python as uniform composable functions.
2. **Declarative YAML Configuration**: Separates prompts, model routing, tool bindings, and policies from Python code—enabling rapid experimentation and reproducible deployments.
3. **Standardized Tool & Agent Interop (`2.3`)**: Bidirectional **MCP (Model Context Protocol)** support (consume external MCP tools *or* expose workflows as an MCP server) plus **A2A** for multi-agent handoffs.
4. **Built-in Profiling & Evaluation (`2.6`)**: Tracks per-step latency, token usage, and tool bottlenecks; includes automated evaluation harnesses (*FreshQA*, *Deep Research Bench*) and native observability exporters (**LangSmith**, **Arize Phoenix**, **Weave**, **Langfuse**).

---

## Reading 3: An Introduction to Large Language Models: Prompt Engineering and P-Tuning
- **Source:** [NVIDIA Technical Blog — Varshney & Surla](https://developer.nvidia.com/blog/an-introduction-to-large-language-models-prompt-engineering-and-p-tuning/)
- **Maps to Objectives:** `2.1`, `2.6`

### Key Architectural Takeaways
1. **Prompt Engineering (Frozen Weights, Zero Training Compute)**:
   - **Zero-Shot**: Direct task instruction relying solely on pre-trained generalization.
   - **Few-Shot**: Supplying input-output demonstration pairs to anchor formatting and domain nuance.
   - **Chain-of-Thought (CoT)**: Prompting intermediate step-by-step reasoning to improve multi-step logic accuracy.
2. **P-Tuning (Prompt Learning)**:
   - Inserts trainable continuous **"virtual token" embeddings** into input/hidden layers while keeping the base LLM weights completely **frozen**.
   - Bridges the gap between prompt engineering (limited by context window & manual trial-and-error) and full fine-tuning (expensive compute/storage).
3. **NVIDIA NeMo Customization Spectrum**:
   `Prompt Engineering` → `P-Tuning (Prompt Learning)` → `PEFT (LoRA / QLoRA)` → `Full SFT & RLHF` (increasing accuracy & domain specialization vs. increasing data & compute investment).

---

## Reading 4: Building Multimodal AI RAG With LlamaIndex, NVIDIA NIM, and Milvus
- **Source:** [YouTube — Multimodal RAG with LlamaIndex, NVIDIA NIM & Milvus](https://www.youtube.com/watch?v=NaT5Eo97_I0)
- **Maps to Objectives:** `2.2`, `2.3`

### Key Architectural Takeaways
1. **The "No Data Left Behind" Problem**: Text-only RAG discards critical charts, diagrams, tables, and embedded images inside enterprise PDFs.
2. **The "Describer" Ingestion Pattern**:
   - **LlamaIndex** orchestrates multimodal parsing, separating text chunks from visual assets.
   - **Vision-Language Model (VLM) NIMs**—e.g., **NeVA** (general image understanding) and **DePlot** (chart/plot-to-table extraction)—convert visual elements into structured text/markdown descriptions.
3. **Vectorization & GPU-Accelerated Search**:
   - **NVIDIA NeMo Retriever Embedding NIM** encodes both text chunks and VLM-generated descriptions.
   - **Milvus** stores vectors and performs low-latency, GPU-accelerated ANN similarity search at enterprise scale.
4. **Generative Synthesis**: LlamaIndex retrieves top-$k$ text + image-caption context and passes it to an **NVIDIA NIM LLM** (e.g., Llama 3 / Nemotron) for grounded multimodal answering.

---

## Reading 5: Design Considerations of Advanced Agentic AI for Real-World Applications
- **Source:** [Medium — Indrajit Kar](https://medium.com/@official.indrajit.kar/design-considerations-of-advanced-agentic-ai-for-real-world-applications-c5ef317ba1e1)
- **Maps to Objectives:** `2.1`, `2.3`, `2.6`

### Key Architectural Takeaways
Compares three implementation patterns for real-world agentic apps:
1. **Structured / Class-Based Workflows (`CODE1`)**: Explicit hardcoded agent sequences. Maximally transparent and debuggable, but rigid on unpredictable inputs.
2. **Dynamic Reasoning Frameworks (`CODE2`)**: Open-ended ReAct tool selection (e.g., `ZERO_SHOT_REACT_DESCRIPTION`). Highly adaptable, but harder to debug due to non-deterministic paths.
3. **Hybrid Architectures (`CODE5` — Recommended)**: Combines explicit deterministic scaffolding with targeted dynamic tool-calling nodes. Separates the **reasoning layer** (deciding *what* to do) from the **execution layer** (tools performing actions) for maintainability and lower token waste.

---

## Readings 6, 7 & 8: Azure Architecture Center — Transient Fault Handling, Retry Pattern & Circuit Breaker Pattern
- **Sources:**
  - [Transient Fault Handling](https://learn.microsoft.com/en-us/azure/architecture/best-practices/transient-faults)
  - [Retry Pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry)
  - [Circuit Breaker Pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)
- **Maps to Objectives:** `2.4`

### Key Architectural Takeaways
1. **Classify Faults First**: Only retry **transient** faults (HTTP `429` rate limit, `502/503/504`, network timeouts, brief DB failover). **Never** retry permanent faults (`400 Bad Request`, `401/403 Auth`, schema validation errors).
2. **Retry Pattern — Exponential Backoff + Jitter**:
   - Exponentially increase wait intervals (`base * 2^attempt`, capped at `max_delay` and `max_retries`).
   - Add **randomized jitter** so concurrent failing clients do not synchronize into a **retry storm / thundering herd**.
   - **Idempotency is mandatory** for mutating tool calls (use an `idempotency_key` so a retried payment/ticket creation doesn't duplicate).
3. **Circuit Breaker Pattern (3-State Machine)**:
   - **CLOSED**: Normal traffic flows; tracks consecutive/windowed failures. Trips to `OPEN` when threshold exceeded.
   - **OPEN**: Fails fast immediately without calling the broken downstream service (prevents cascading timeouts & thread exhaustion). Starts a `cooldown_timeout`.
   - **HALF-OPEN**: After cooldown, lets a small probe of trial requests through. If probe succeeds → `CLOSED`; if probe fails → immediately back to `OPEN`.
   - **Distributed State**: In multi-pod Kubernetes deployments, share breaker state via low-latency store (Redis) when cross-instance coordination is needed.

---

## Recommended NVIDIA Courses Alignment
- **[Building RAG Agents With LLMs (DLI S-FX-15)](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-15+V1)**: Streaming chains, stateful dialog management, tool integration, and RAG grounding via NVIDIA NIM.
- **[Building Agentic AI Applications with LLMs (DLI C-FX-25)](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+C-FX-25+V1)**: End-to-end tool creation, error recovery, dynamic conversation flows, and iterative decision refinement.
