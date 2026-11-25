# Domain 07 — Suggested Readings Synthesis

Source-by-source distilled takeaways from all 18 Suggested Readings in **Domain 07: NVIDIA Platform Implementation (7% Exam Weight)**, mapped to objectives `7.1`–`7.5`.

---

## Readings 1–2: NVIDIA NeMo Guardrails (Developer Docs & GitHub)
- **Sources:** [developer.nvidia.com/nemo-guardrails](https://developer.nvidia.com/nemo-guardrails) · [github.com/NVIDIA/NeMo-Guardrails](https://github.com/NVIDIA/NeMo-Guardrails)
- **Maps to Objectives:** `7.1`

### Key Architectural Takeaways
1. **The 5 Programmable Rail Types**:
   - **Input Rails**: Intercept user prompts *before* the LLM (jailbreak/prompt injection, PII masking, toxicity moderation).
   - **Dialog Rails**: Govern multi-turn conversational flows via **Colang** (canonical intents, topic boundaries, deterministic fallback steering).
   - **Retrieval Rails**: Filter/verify RAG chunks *before* prompt injection (blocks poisoned/untrusted passages).
   - **Execution Rails**: Gate custom actions and tool calls (input & output validation, authorization checks).
   - **Output Rails**: Post-process generated answers *before* reaching the user (fact-checking, hallucination detection, policy/PII filtering).
2. **Colang (1.0 & 2.0)**: Python-like DSL (`.co` files) defining user intents, bot flows, and event-driven guardrails.
3. **Production Deployment**: Same YAML + Colang configs move seamlessly from local `nemoguardrails` Python SDK to the containerized **NeMo Guardrails Microservice** on Kubernetes backed by safety NIMs (Nemotron Content Safety / Llama Guard).

---

## Readings 3–6: NVIDIA NIM, Llama-Nemotron API & AI Agents Blueprint
- **Sources:** [Run:ai NIM Inference](https://docs.run.ai/v2.20/Researcher/workloads/inference/nim-inference/) · [Llama-Nemotron API](https://apidog.com/blog/use-nvidia-llama-nemotron-api/) · [Deploy Nemotron-70B Cloud VM](https://dev.to/nodeshiftcloud/how-to-deploy-llama-31-nemotron-70b-instruct-on-a-virtual-machine-in-the-cloud-3777) · [AI Agents Blueprint](https://blogs.nvidia.com/blog/ai-agents-blueprint/)
- **Maps to Objectives:** `7.2`, `7.5`

### Key Takeaways
- **NVIDIA NIM** packages optimized inference engines (TensorRT-LLM / vLLM / Triton), tokenizers, and an **OpenAI-compatible REST/gRPC API** (`/v1/chat/completions`, `/v1/embeddings`, `/v1/ranking`) inside self-contained enterprise containers pulled from **NGC** (`nvcr.io/nim/...`).
- **Deploy Anywhere**: Identical API contract across `build.nvidia.com` (hosted prototype), cloud VMs (Docker + `--gpus all`), and Kubernetes clusters (Helm / Run:ai).

---

## Readings 7–10: NVIDIA NeMo Agent Toolkit (NAT / AIQ Toolkit) & Code Generation Tutorial
- **Sources:** [developer.nvidia.com/nemo-agent-toolkit](https://developer.nvidia.com/nemo-agent-toolkit) · [docs.nvidia.com/aiqtoolkit](https://docs.nvidia.com/aiqtoolkit/index.html) · [Improve AI Code Gen with NAT](https://developer.nvidia.com/blog/improve-ai-code-generation-using-nvidia-agent-intelligence-toolkit/)
- **Maps to Objectives:** `7.3`

### Key Takeaways
- Scaffolds workflows (`aiq workflow create` / `nat run --config_file workflow.yml`), wraps LangGraph/CrewAI/LlamaIndex agents in declarative YAML, pairs **code generation NIMs + sandboxed test execution + reflection debugging**, and adds built-in profiling, evaluation, MCP interoperability, and Arize Phoenix/OpenTelemetry tracing.

---

## Readings 11–18: TensorRT-LLM, Triton Batchers/Backends/Ensembles & Mastering LLM Inference Optimization
- **Sources:** [Mastering LLM Inference Optimization](https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/) · [Triton Batchers](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/batcher.html) · [Triton Backends](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/backend/README.html) · [TensorRT Best Practices](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/best-practices.html) · [NeMo Framework Perf & Data Curation Guides](https://docs.nvidia.com/nemo-framework/user-guide/latest/performance/performance-guide.html)
- **Maps to Objectives:** `7.4`, `7.5`

### Key Takeaways
1. **Triton Batchers**: **Dynamic Batcher** (stateless models; groups requests within `max_queue_delay_microseconds`) vs. **Sequence Batcher** (stateful models; routes correlated sequences via `start`/`ready`/correlation IDs to the same instance + Implicit State Management).
2. **Triton Pipelines**: **Model Ensemble** (declarative no-code DAG in `config.pbtxt`, zero extra network hops) vs. **Business Logic Scripting (BLS)** (Python backend enabling `if/else`, loops, and data-dependent multimodal routing inside Triton).
3. **LLM Inference Optimization**: **Prefill** (compute-bound) vs. **Decode** (memory-bandwidth-bound); solved via **Paged KV Cache**, **In-Flight Batching**, **Quantization (FP8/INT4)**, and **Speculative Decoding** (draft model proposes tokens, target model verifies in one parallel forward pass).
