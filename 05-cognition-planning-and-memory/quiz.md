# Domain 05 — Practice Quiz: Cognition, Planning, and Memory

10 scenario-based questions styled after the **NVIDIA-Certified Professional: Agentic AI (NCP-AAI)** exam, covering Objectives `5.1`–`5.5`.

---

### Q1 (Objective 5.1 — Time-Weighted Episodic Memory)
Your enterprise assistant uses pure cosine similarity over a vector store for episodic memory. Users complain that when they update a project deadline today, the agent keeps quoting the old deadline from 4 months ago because the old note had slightly closer phrasing. What is the best fix?

- A) Increase the embedding dimension size
- B) Combine **semantic similarity + exponential recency decay + importance weighting** (Time-Weighted Retriever) AND run **conflict resolution (superseding outdated facts on write)**
- C) Delete all memories older than 1 hour
- D) Switch temperature to 0.9

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Pure semantic similarity ignores time and contradictions. Combining similarity with **recency decay** ($e^{-\lambda \Delta t}$) + **importance scoring**, and superseding conflicting facts during memory consolidation, ensures fresh facts win.
</details>

---

### Q2 (Objective 5.1 & NVIDIA Platform — Jamba 1.5 Hybrid Architecture)
Why does the **Jamba 1.5** hybrid architecture (interleaving **Mamba SSM** layers with Transformer self-attention and MoE layers) dramatically improve long-context agentic workloads (up to 256K tokens) compared to pure Transformers?

- A) It removes all neural network weights
- B) Mamba layers operate in **linear $O(n)$ time** with constant recurrent state while only a fraction of layers (e.g., 1:7) use attention—**slashing KV-cache VRAM drastically** (~4 GB at 256K) while preserving Transformer in-context learning
- C) It runs exclusively on CPUs
- D) It disables multi-turn memory

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Standard Transformers suffer huge KV-cache VRAM growth and quadratic attention cost at long contexts. Jamba's striped Mamba-Transformer-MoE design cuts KV-cache size dramatically while retaining strong in-context learning and high throughput up to 256K tokens.
</details>

---

### Q3 (Objective 5.3 — The 5 Planning Pillars / External Module-Aided Planning)
A supply-chain agent receives natural-language constraints for routing 80 delivery trucks across 400 warehouses with strict time windows and fuel limits. Pure Chain-of-Thought prompting consistently produces invalid or suboptimal routes. Which planning pillar from *arXiv:2402.02716* (and NVIDIA tool) solves this best?

- A) Zero-Shot CoT
- B) **External Module-Aided Planning** (`LLM+P` / formalizing constraints into a symbolic/OR solver such as **NVIDIA cuOpt**)
- C) Increasing `top_p` to 1.0
- D) Pure reactive stimulus-response rules

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
LLMs excel at translating messy natural language into formal problem specs, while classical/GPU-accelerated solvers (**PDDL / OR-Tools / NVIDIA cuOpt**) excel at exact combinatorial optimization.
</details>

---

### Q4 (Objective 5.2 — Self-Consistency vs. Tree-of-Thoughts)
You need higher accuracy on a tricky financial eligibility calculation with a modest latency budget (no backtracking needed, just reducing single-sample reasoning errors). Which reasoning framework gives the best accuracy-to-complexity trade-off?

- A) **Self-Consistency (CoT-SC)** — sample $K$ diverse Chain-of-Thought paths and take the majority vote on the final answer
- B) Unbounded Depth-First Search over 10,000 thought nodes
- C) Zero-shot direct answer without reasoning
- D) Disabling tools

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
**Self-Consistency (CoT-SC)** samples $K$ independent CoT paths (which can be batched in parallel on Triton/NIM!) and takes a majority vote—boosting accuracy significantly with predictable $K\times$ compute and no tree-search overhead.
</details>

---

### Q5 (Objective 5.3 — Parallel DAG vs. Sequential Planning)
A research agent's plan requires: `Step A (fetch SEC filing)`, `Step B (fetch market news)`, `Step C (fetch competitor metrics)`, and `Step D (synthesize report from A, B, C)`. Running them sequentially takes 9 seconds. How should the planner structure execution?

- A) Run them sequentially twice for safety
- B) Express the plan as a **DAG** (`D depends_on [A, B, C]`) and execute independent steps `A, B, C` in **parallel**, cutting wall-clock latency to ~3s + synthesis
- C) Merge all 4 steps into one prompt without tools
- D) Drop Steps B and C

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Modeling plans as a **DAG with explicit `depends_on` edges** allows the executor (e.g., LLMCompiler / NVIDIA NAT Agent Performance Primitives) to fan out independent steps concurrently before running dependent synthesis.
</details>

---

### Q6 (Objective 5.4 — Stateful Orchestration & Checkpointing)
A 10-step agent workflow runs for 15 minutes and requires human legal sign-off at Step 6 (which may take 6 hours). What stateful orchestration mechanism enables pausing at Step 6 without holding a Python process open in RAM and surviving pod restarts?

- A) `time.sleep(21600)` inside a Kubernetes pod
- B) **Per-step durable checkpointing** (persisting typed state to Postgres/Redis keyed by `thread_id`) + HITL interrupt/resume
- C) Storing state in a global Python list
- D) Restarting from Step 1 after legal signs off

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Durable per-step checkpointing (e.g., LangGraph checkpointers backed by Postgres/Redis) serializes state at Step 6, frees worker resources while waiting for legal approval, and resumes cleanly from Step 6 via `thread_id` even after pod restarts.
</details>

---

### Q7 (Objective 5.5 — Grounded Reflection vs. Un-Grounded Self-Critique)
You add a generic *"Double-check your answer and fix any mistakes"* self-reflection loop to a coding agent without running tests. Surprisingly, accuracy **drops** by 6% because the agent second-guesses correct solutions. Why, and how do you fix it?

- A) LLMs cannot write code
- B) **Un-grounded self-reflection** suffers from sycophancy/flip-flopping; ground reflection in **external objective feedback** (unit tests, compiler errors, linter/schema verifiers — the **CRITIC / Reflexion** pattern)
- C) Increase reflection rounds from 2 to 15
- D) Remove the system prompt

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Without an external verifier signal, pure LLM self-critique frequently flips correct answers to wrong ones. Grounding reflection in objective tool/test/verifier feedback makes iterative refinement genuinely accurate.
</details>

---

### Q8 (Objective 5.5 & NVIDIA NeMo RL — GRPO & RLVR)
In **NVIDIA NeMo RL**, why is **GRPO (Group Relative Policy Optimization)** paired with **RLVR (Reinforcement Learning with Verifiable Rewards)** widely used to train reasoning models like Nemotron?

- A) GRPO requires training three separate critic networks
- B) GRPO computes advantages by comparing a **group of generated rollouts against each other without needing a separate critic/value model**, while RLVR supplies objective verifiable rewards (math checkers, code unit tests, tool verifiers)
- C) GRPO only works for image generation
- D) GRPO replaces all inference serving GPUs

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**GRPO** eliminates the memory/compute overhead of a separate value/critic network by estimating advantages across a group of sampled rollouts, and **RLVR** grounds policy updates in objective, verifiable reward environments.
</details>

---

### Q9 (Objective 5.1 — Cognitive Memory Taxonomy & MCP)
An enterprise wants to store: (1) active turn scratchpad, (2) timestamped past support resolutions, (3) product catalog facts, and (4) versioned refund SOPs—and share them across both a LangGraph agent and a CrewAI agent. How do these map to the **4-tier cognitive memory model**, and what standard decouples memory access?

- A) Working, Episodic, Semantic, Procedural memory — decoupled via an **MCP (Model Context Protocol) Memory Server**
- B) L1, L2, L3, and Disk Cache — decoupled via FTP
- C) All four should be concatenated into a single `.txt` file
- D) Only Procedural memory is needed

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
(1) Working, (2) Episodic, (3) Semantic, and (4) Procedural memory form the standard 4-tier cognitive taxonomy (CoALA / IBM), and exposing memory CRUD behind an **MCP Memory Server** makes it interoperable across LangGraph, CrewAI, and NVIDIA NAT.
</details>

---

### Q10 (Objective 5.5 — Three Timescales of Adaptation)
A production agent repeatedly misformats SQL queries for a specific enterprise dialect. You want an immediate improvement today (zero GPU training) and a permanent latency/accuracy upgrade next month. Which two-stage adaptation strategy fits best?

- A) Do nothing until next year
- B) **Today (Timescale 2)**: Store verified SQL failure→fix lessons in episodic memory / dynamic few-shot retrieval; **Next Month (Timescale 3)**: Curate verified traces and fine-tune via **NVIDIA NeMo Customizer / NeMo RL (LoRA / DPO / RLVR)** gated by `nat eval`
- C) Raise temperature to 1.2 today and disable SQL validation next month
- D) Clear episodic memory every minute

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Episodic memory + dynamic few-shot gives immediate zero-training adaptation today, while feeding verified traces through the NVIDIA Data Flywheel into LoRA/DPO/RLVR delivers permanent weight-level mastery and lower prompt token cost next month.
</details>
