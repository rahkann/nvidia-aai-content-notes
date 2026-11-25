# Domain 03 — Suggested Readings Synthesis

Source-by-source distilled takeaways from all Suggested Readings and DLI courses in **Domain 03: Evaluation and Tuning (13% Exam Weight)**, mapped to objectives `3.1`–`3.5`.

---

## Readings 1–6: NVIDIA NeMo Agent Toolkit (NAT / formerly Agent Intelligence / AIQ Toolkit)
- **Sources:**
  - [NVIDIA Agent Intelligence Toolkit Overview](https://docs.nvidia.com/aiqtoolkit/latest/index.html)
  - [Tutorials](https://docs.nvidia.com/aiqtoolkit/latest/tutorials/index.html) · [FAQ](https://docs.nvidia.com/aiqtoolkit/latest/resources/faq.html) · [Launching API Server & UI](https://docs.nvidia.com/nemo/agent-toolkit/1.1/quick-start/launching-ui.html)
  - [NVIDIA NeMo Agent Toolkit | GitHub](https://github.com/NVIDIA/NeMo-Agent-Toolkit)
  - [Powering the Next Generation of AI Agents (NVIDIA AI)](https://www.nvidia.com/en-us/ai/)
- **Maps to Objectives:** `3.1`, `3.2`, `3.3`, `3.4`, `3.5`

### Key Architectural Takeaways
1. **Offline Evaluation (`nat eval` / `aiq eval`)**: Runs automated evaluation pipelines against golden datasets and trajectory formats (e.g., ATIF) to score accuracy, groundedness, safety, and tool selection before deployment.
2. **Granular Profiler (`profiler`)**: Instruments every workflow, agent node, LLM call, and tool invocation via OpenTelemetry (exporting to **Arize Phoenix**, **LangSmith**, **Weave**, **Langfuse**) to measure latency, input/output tokens, and bottlenecks.
3. **Automated Optimizer (`optimizer`)**: Systematically tunes hyperparameters, prompt templates, and structured output configs against target quality/latency/cost objectives—paired with Agent Performance Primitives (parallel tool calls, speculative branching, priority routing).
4. **YAML-Driven Reproducibility & UI**: Declarative YAML workflow configs (`nat run --config_file workflow.yml`, `nat serve`) + interactive chat UI let teams compare candidate model/prompt variants cleanly without code forks.

---

## Reading 7: Evaluating RAG and Semantic Search Systems (NVIDIA DLI S-FX-32)
- **Source:** [NVIDIA DLI S-FX-32](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-32+V1)
- **Maps to Objectives:** `3.1`, `3.2`, `3.5`

### Key Takeaways (Decoupled RAG Evaluation)
Always evaluate **Retrieval** and **Generation** separately so you know *which* stage caused a failure:
- **Retrieval Metrics**:
  - **Recall@K**: Fraction of all truly relevant documents retrieved in the top $K$. Low Recall@K means the LLM never even saw the right evidence.
  - **MRR (Mean Reciprocal Rank)**: $1 / \text{rank}$ of the *first* relevant document. Crucial when a single authoritative source must appear at rank 1.
  - **NDCG@K (Normalized Discounted Cumulative Gain)**: Evaluates *graded* relevance (0/1/2/3) while logarithmically discounting relevant items ranked lower.
- **Generation Metrics (LLM-as-a-Judge / Ragas)**:
  - **Faithfulness (Context Adherence)**: Is every claim in the answer strictly supported by retrieved context? (Detects hallucinations.)
  - **Answer Relevance / Groundedness**: Does the answer directly address the user's query without drifting off-topic?
- **Temporal Sensitivity**: Evaluates how search relevance degrades when facts change over time.

---

## Reading 8: AI Agents for Beginners — Lesson 10: AI Agents in Production (Microsoft)
- **Source:** [microsoft.github.io/ai-agents-for-beginners/10-ai-agents-production](https://microsoft.github.io/ai-agents-for-beginners/10-ai-agents-production/)
- **Maps to Objectives:** `3.1`, `3.2`, `3.3`, `3.4`, `3.5`

### Key Takeaways
1. **Traces & Spans**: Every end-to-end run is a **Trace** composed of **Spans** (individual LLM calls, RAG retrievals, tool executions) tagged with metadata (customer tier, model version).
2. **Four Core Production Metrics**: **Latency** (end-to-end & per-span), **Cost** (multi-step token accumulation), **Error/Failure Rate**, and **User Feedback** (explicit thumbs/ratings + implicit rephrase/abandonment signals).
3. **Offline + Online Eval Loop**: Offline synthetic/golden CI suites catch regressions before merge; online monitoring feeds real-world failures back into evaluation datasets.
4. **Unit-Economics Levers**: **Hierarchical Model Routing** (SLMs for simple triage, frontier LLMs for deep reasoning), **Semantic/Response Caching**, and **Context Trimming** to prevent token bloat.

---

## Reading 9: Agentic AI: The Top 5 Challenges and How to Overcome Them (Confluent)
- **Source:** [confluent.io — Adi Polak](https://www.confluent.io/blog/agentic-ai-the-top-5-challenges-and-how-to-overcome-them/)
- **Maps to Objectives:** `3.1`, `3.3`, `3.5`

### Key Takeaways
1. **Reasoning Quality**: Requires extensive iterative simulation (hundreds/thousands of plan-act-observe trials) before trusting autonomous execution.
2. **Reliability & Predictability**: Combine human feedback loops, strict guardrails, and continuous testing to bound non-deterministic agent paths.
3. **Privacy & Security**: Enforce strict data isolation, containerization, and PII anonymization before context reaches models.
4. **Data Freshness**: Stale data causes hallucinations; feed real-time enterprise streams (Kafka/Flink) into agent context.
5. **ROI vs. Investment**: Start with high-impact, measurable use cases (code testing, IT help desk) and track unit economics closely.

---

## Reading 10: Navigating the Challenges: 5 Common Pitfalls in Agentic AI Adoption (CapTech) & Oracle Overview
- **Sources:**
  - [CapTech — 5 Common Pitfalls](https://www.captechconsulting.com/articles/navigating-the-challenges-5-common-pitfalls-in-agentic-ai-adoption)
  - [Oracle — Agentic AI](https://www.oracle.com/artificial-intelligence/agentic-ai/)
- **Maps to Objectives:** `3.3`, `3.5`

### Key Takeaways
- Most adoption failures are **people, process, and governance** failures rather than pure model failures: (1) Tech-only mindset, (2) Unaligned ROI/leadership expectations, (3) AI literacy gaps, (4) Not involving end-user change champions (start with co-pilot HITL before full autonomy), and (5) Overlooking governance/Responsible AI.
- Embedding end-users early creates **structured human feedback loops** that align agent evaluation KPIs with actual business value.
