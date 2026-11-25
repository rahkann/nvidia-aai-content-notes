# Domain 05 — Suggested Readings Synthesis

Source-by-source distilled takeaways from all Suggested Readings in **Domain 05: Cognition, Planning, and Memory (10% Exam Weight)**, mapped to objectives `5.1`–`5.5`.

---

## Reading 1: Understanding the Planning of LLM Agents: A Survey (arXiv:2402.02716)
- **Source:** [arXiv:2402.02716 — Huang et al.](https://arxiv.org/abs/2402.02716)
- **Maps to Objectives:** `5.2`, `5.3`, `5.4`, `5.5`

### The 5-Pillar Planning Taxonomy (Exam Must-Know!)
1. **Task Decomposition**: Divide-and-conquer complex goals into sub-tasks. Two execution styles: *Decomposition-First* (Plan-and-Solve, HuggingGPT) vs. *Interleaved* (ReAct, CoT).
2. **Multi-Plan Selection**: Generate multiple candidate plans/paths and evaluate to pick the best—**Tree-of-Thoughts (ToT)**, **Graph-of-Thoughts (GoT)**, **Self-Consistency (CoT-SC)**.
3. **External Module-Aided Planning**: Translate natural language constraints into formal symbolic representations (e.g., **PDDL**) and delegate exact optimization/constraint solving to classical symbolic planners (**LLM+P**, **LLM+PDDL**).
4. **Reflection and Refinement**: Agent critiques its own execution outputs/errors and iteratively revises its plan—**Reflexion**, **CRITIC**, **Self-Refine**.
5. **Memory-Augmented Planning**: Retrieve past successful/failed trajectories externally (**RAG-based episodic memory**: REMEMBER, MemoryBank) or embed experience into weights (**Embodied memory** via LoRA / PEFT).

---

## Reading 2: Jamba 1.5 LLMs Leverage Hybrid Architecture (NVIDIA Technical Blog)
- **Source:** [NVIDIA Developer Blog — Jamba 1.5](https://developer.nvidia.com/blog/jamba-1-5-llms-leverage-hybrid-architecture-to-deliver-superior-reasoning-and-long-context-handling)
- **Maps to Objectives:** `5.1`, `5.2`

### Key Architectural Takeaways
- **Hybrid Mamba (SSM) + Transformer + MoE**: Interleaves linear-time **$O(n)$ Mamba State Space Model** layers with standard Transformer self-attention layers (1:7 attention-to-Mamba ratio) and Mixture-of-Experts (MoE) layers.
- **Dramatic KV-Cache Reduction**: Standard Transformers suffer huge VRAM KV-cache growth at long contexts; Jamba's sparse attention layers cut KV-cache memory drastically (e.g., ~4 GB KV cache for a **256K-token** context window!).
- **Agentic Significance**: Enables long-context working memory (hundreds of pages, entire codebases, long multi-turn trajectories) at multiples of pure-Transformer throughput without losing Transformer-grade in-context learning.

---

## Reading 3: NVIDIA NeMo RL Documentation & NVIDIA NeMo
- **Sources:**
  - [NVIDIA NeMo RL Docs](https://docs.nvidia.com/nemo/rl/latest/index.html)
  - [NVIDIA NeMo Platform](https://www.nvidia.com/en-us/ai-data-science/products/nemo/)
- **Maps to Objectives:** `5.2`, `5.5`

### Key Architectural Takeaways
1. **Algorithms for Reasoning & Adaptive Alignment**:
   - **GRPO (Group Relative Policy Optimization)**: On-policy RL used heavily to train reasoning models (e.g., Nemotron reasoning loops) by comparing groups of rollouts without needing a separate critic/value network.
   - **DAPO & CISPO**: Stabilized extensions of group policy optimization.
   - **DPO (Direct Preference Optimization)**: RL-free alignment directly on `(chosen, rejected)` preference pairs.
   - **RLVR (Reinforcement Learning with Verifiable Rewards)**: Multi-environment verifiable rewards (math checkers, unit-tested code sandboxes, tool-use verifiers).
   - **On-Policy Distillation (MOPD)**: Distills deep reasoning behaviors from teacher models into fast student models.
2. **Infrastructure**: Combines **vLLM** (fast async rollouts), **PyTorch DTensor / Megatron-Core** (TP/PP/CP/EP training), and **Ray** actor orchestration.

---

## Readings 4 & 5: AI Agent Memory (IBM) & MCP Agent Memory Management
- **Sources:**
  - [IBM — AI Agent Memory](https://www.ibm.com/think/topics/ai-agent-memory)
  - [MCP Agent Memory Types, Management, Implementation](https://www.byteplus.com/en/topic/542179?title=mcp-agent-memory-types-management-implementation)
- **Maps to Objectives:** `5.1`, `5.4`

### Key Takeaways
1. **CoALA / IBM 4-Tier Cognitive Memory**:
   - **Working Memory**: Active prompt context window / volatile scratchpad.
   - **Episodic Memory**: Time-ordered past interactions, tool trajectories, and outcomes.
   - **Semantic Memory**: Generalized facts, user profiles, domain knowledge (Vector DB / KG).
   - **Procedural Memory**: "How-to" SOPs, system prompts, tool policies (version-controlled registry).
2. **MCP Memory Servers**: Decouple memory CRUD (`store`, `retrieve`, `summarize`, `forget`) from specific agent frameworks by exposing persistent backends (Postgres/pgvector, Neo4j, SQLite) as standardized MCP tools.
3. **Enterprise Lifecycle Governance**: Extraction, summarization, deduplication, expiry/forgetting (GDPR), and strict identity/tenant scoping.

---

## Reading 6: In-Context Learning (and arXiv:2310.10501 Note)
- **Source:** Listed as *Large Language Models Are in Context Learners* (the PDF hyperlink points to `arXiv:2310.10501`, which is NVIDIA's *NeMo Guardrails* paper).
- **Maps to Objectives:** `5.1`, `5.2`, `5.5`
- **Key Takeaway**: **In-Context Learning (ICL)** lets an LLM adapt to new tasks dynamically at inference time from examples/episodes placed in working memory **without updating model weights**—forming the cognitive foundation of dynamic few-shot prompting and episodic memory retrieval.
