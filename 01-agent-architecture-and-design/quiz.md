# Domain 01 — Practice Quiz: Agent Architecture and Design

10 scenario-based questions styled after the **NVIDIA-Certified Professional: Agentic AI (NCP-AAI)** exam, covering Objectives `1.1`–`1.8`. Try answering each before expanding the rationale!

---

### Q1 (Objective 1.2 — Agent Paradigms & ReAct)
An enterprise customer-service agent must immediately block policy-violating inputs within <50ms, while also decomposing complex multi-turn refund investigations across billing, shipping, and policy APIs. Which agent architecture best fits this requirement?

- A) Purely reactive agent
- B) Purely deliberative agent
- C) Hybrid agent architecture (reactive guardrail/routing layer + deliberative ReAct/planning loop)
- D) Static linear prompt chain

<details>
<summary>Answer & Rationale</summary>

**Correct: C**  
A **hybrid architecture** combines a fast, low-latency reactive layer (e.g., NeMo Guardrails input rails / intent router) for immediate policy enforcement with a deliberative reasoning-and-action layer (e.g., ReAct / stateful planner) for multi-step tool orchestration. Purely reactive lacks multi-step planning; purely deliberative adds unnecessary latency to immediate safety blocks.
</details>

---

### Q2 (Objective 1.2 — ReAct Production Safety)
Your ReAct agent occasionally gets stuck calling `lookup_customer_by_id` with the same invalid ID 15 times in a row before timing out. What is the **best** combination of architectural fixes?

- A) Increase the LLM temperature to 1.2 so it tries different IDs
- B) Enforce `max_iterations`, track duplicate `(tool_name, args)` calls, and return structured, actionable error observations (e.g., suggesting fallback search by email)
- C) Remove the `Observation` step so the agent doesn't see errors
- D) Switch from native function calling to regex-parsed text ReAct

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Production ReAct loops require bounded `max_iterations`, duplicate tool-call detection, and actionable error observations so the model can self-correct or gracefully escalate. Increasing temperature introduces hallucinations; removing observations breaks ReAct; regex parsing is less reliable than native JSON tool calling.
</details>

---

### Q3 (Objective 1.3 — Agent-to-Agent Communication)
In a 5-agent financial compliance workflow, agents pass free-form natural language summaries to each other. Over 4 hops, exact transaction IDs and dollar amounts are frequently altered or dropped, and two agents occasionally enter an infinite delegation loop. Which two changes directly solve both issues?

- A) Increase the context window size and lower temperature to 0
- B) Use versioned, schema-validated JSON message envelopes (with exact typed fields + `correlation_id`) and enforce a `hop_count` / `ttl` limit
- C) Merge all 5 agents into a single prompt with 40 tools
- D) Switch from HTTP to WebSockets

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Unstructured prose across hops causes "telephone game" data degradation; schema-validated envelopes preserve exact typed fields. Tracking `hop_count` / `ttl` (and visited agent IDs) prevents infinite agent ping-pong loops.
</details>

---

### Q4 (Objective 1.4 — Memory Management & Security)
A multi-tenant enterprise assistant stores long-term user preferences in a shared vector database. During testing, User B's agent retrieves a confidential project note originally saved by User A because both asked about "Q4 budget". What failed, and what is the fix?

- A) The embedding model had too few dimensions; switch to a larger embedding model
- B) Missing tenant/user isolation at retrieval; enforce mandatory `tenant_id` / `user_id` metadata filtering (or per-tenant namespaces) on every long-term memory query
- C) Short-term sliding window was too small; increase the sliding window to 50 turns
- D) The vector index was not quantized

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Long-term semantic memory shared across tenants must enforce strict metadata filtering (`tenant_id`, `user_id`) or isolated namespaces at the retrieval layer—semantic similarity alone will happily match across tenants.
</details>

---

### Q5 (Objective 1.5 — Multi-Agent Orchestration & Separation of Duties)
A regulated bank wants to automate ML credit-risk model development and independent compliance validation (similar to *arXiv:2502.05439*). Why is a **hierarchical multi-crew architecture** (Modeling Crew + independent Model Risk Management Crew + HITL checkpoints) preferred over a single ReAct agent?

- A) It guarantees zero LLM latency
- B) It enforces separation of duties, least-privilege tool scoping, independent verification, and auditable HITL approval gates
- C) Single ReAct agents cannot call Python code executors
- D) It eliminates the need for evaluation metrics

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Separating builder agents (Modeling Crew) from independent auditor agents (MRM Crew) enforces separation of duties, prevents tool/prompt overload, and creates auditable governance checkpoints before production sign-off.
</details>

---

### Q6 (Objective 1.6 — Control-Flow Selection)
An insurance claims workflow has a strict 4-step SOP (*Extract Claim Fields → Verify Policy Coverage → Calculate Payout → Generate Letter*), except Step 2 may loop back once to request missing documents and Step 3 must pause for up to 24 hours for a human adjuster's approval if payout > $10,000. Which orchestration pattern is most appropriate?

- A) Stateless single-turn prompt
- B) Open-ended decentralized agent swarm
- C) Stateful graph orchestration (e.g., LangGraph) with deterministic edges, a bounded retry cycle, and durable checkpointing for HITL pause/resume
- D) Tree-of-Thoughts (ToT) beam search

<details>
<summary>Answer & Rationale</summary>

**Correct: C**  
Stateful graph orchestration gives deterministic control for the known SOP, supports a bounded cycle for document retry, and provides durable checkpointing so execution can pause for 24 hours waiting on human approval and resume cleanly.
</details>

---

### Q7 (Objective 1.7 — Knowledge Graphs & Relational Reasoning)
A fraud detection agent uses standard vector RAG over historical fraud reports, yet fails to detect a new synthetic-identity ring where three "clean" accounts share a hidden 2-hop link through a burner device and a shell merchant address. What architectural addition best solves this?

- A) Increase vector RAG `top_k` from 5 to 50
- B) Integrate a Knowledge Graph (`User ↔ Device ↔ Merchant ↔ Address`) so a Graph Detective agent performs bounded $k$-hop relational traversal and feeds exact paths into risk synthesis
- C) Fine-tune the LLM on last year's fraud reports
- D) Add a longer system prompt warning the LLM about synthetic identities

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Vector similarity cannot reliably discover indirect multi-hop structural links across entities. A Knowledge Graph enables exact, explainable $k$-hop traversal (and GPU-accelerated graph analytics with NVIDIA cuGraph at scale) to expose hidden rings.
</details>

---

### Q8 (Objective 1.8 — Scalability & NVIDIA AI Factory)
Your multi-agent system runs on Kubernetes and uses a 70B reasoning NIM for every single step—including simple JSON field extraction and intent classification—causing high GPU costs and p95 latency spikes. According to the **NVIDIA AI Factory / AI-Q Blueprint** best practices, what should you implement?

- A) Move all session state into local Python dictionaries inside each pod
- B) Implement **Dynamic Model Routing** (routing simple triage/extraction to fast smaller NIMs and reserving 70B+ reasoning NIMs for complex synthesis) plus KV-cache prefix-friendly prompts
- C) Replace all NIMs with CPU-only inference
- D) Disable batching in Triton Inference Server

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
NVIDIA's AI-Q Blueprint and AI Factory white paper specifically recommend **dynamic model routing** (matching model depth to task complexity) alongside standardized NIM serving, in-flight batching, and prefix-cache-friendly prompts to optimize both cost and latency.
</details>

---

### Q9 (Objective 1.1 & NVIDIA Blueprints — Customer Service Virtual Assistant)
In the **NVIDIA AI Blueprint for AI Virtual Assistants**, what are the **three core architectural building blocks**?

- A) Pre-training Pipeline, RLHF Pipeline, and Quantization Pipeline
- B) Data Ingestion & Retrieval Pipeline (NeMo Retriever NIM), The AI Agent (LangGraph + LLM NIM), and Customer Service Operations Pipeline (post-interaction analytics & feedback)
- C) CUDA Kernel Engine, NVLink Fabric, and BlueField DPU
- D) Prompt Chain, Vector Database, and Firewall

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
NVIDIA's Customer Service NIM Blueprint explicitly decomposes the solution into: (1) Data Ingestion & Retrieval Pipeline (structured + unstructured via NeMo Retriever NIM), (2) The AI Agent (LangGraph + LLM NIM), and (3) Customer Service Operations Pipeline (sentiment, CSAT, resolution metrics, continuous improvement), optionally extended with Riva/Audio2Face NIMs.
</details>

---

### Q10 (Objective 1.8 — KV-Cache Prefix Optimization)
A ReAct agent inserts `Current timestamp: 2026-11-24T17:40:12Z` on line 1 of its 3,000-token system prompt + tool schema on every turn. Performance profiling shows unexpectedly high Time-To-First-Token (TTFT) on TensorRT-LLM / NIM. Why?

- A) LLMs cannot parse ISO-8601 timestamps
- B) Placing a dynamic timestamp at the very beginning of the prompt invalidates KV-cache prefix reuse on every turn; moving dynamic fields to the end of the prompt restores prefix caching
- C) System prompts must be under 500 tokens on NVIDIA NIM
- D) ReAct agents cannot benefit from KV caching

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Prefix KV-caching matches tokens sequentially from index 0. Any dynamic token at the start of the prompt forces full prefill recomputation of the remaining 3,000 static tokens on every ReAct step. Keep static instructions and tool schemas at the prefix and append dynamic timestamps/state at the end.
</details>
