# Domain 03 — Practice Quiz: Evaluation and Tuning

10 scenario-based questions styled after the **NVIDIA-Certified Professional: Agentic AI (NCP-AAI)** exam, covering Objectives `3.1`–`3.5`.

---

### Q1 (Objective 3.1 & 3.5 — Decoupled RAG Diagnosis)
Your RAG agent's evaluation pipeline reports: **Recall@5 = 0.94**, **MRR = 0.89**, **Faithfulness = 0.58**, and **Answer Correctness = 0.61**. Where is the primary bottleneck, and what is the best targeted fix?

- A) The vector database index is broken; rebuild the embedding index
- B) Retrieval is working well, but the **generator is hallucinating / ignoring retrieved context**; lower temperature (`0.0`), tighten groundedness/citation prompts, and add NeMo Guardrails fact-checking
- C) Increase `top_k` from 5 to 50
- D) Switch from cosine similarity to Euclidean distance

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
High Recall@5 (0.94) and high MRR (0.89) prove the retriever is already surfacing the right evidence near the top. Low Faithfulness (0.58) pinpoints a **generation grounding failure** (hallucination), which is addressed at the generator/prompt/guardrail layer—not by changing the vector index.
</details>

---

### Q2 (Objective 3.1 — IR Metrics: Recall vs. MRR vs. NDCG)
You are evaluating a legal RAG retriever where documents have **graded relevance scores** (`0 = irrelevant`, `1 = background`, `2 = partial clause`, `3 = exact controlling statute`), and ranking a `3` at position 1 matters much more than ranking it at position 5. Which metric best captures this?

- A) Binary Accuracy
- B) **NDCG@K (Normalized Discounted Cumulative Gain)**
- C) BLEU score
- D) Token Throughput (tokens/sec)

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**NDCG@K** specifically accounts for **graded relevance** and logarithmically discounts relevant items that appear lower in the ranked list, unlike binary Recall@K or single-hit MRR.
</details>

---

### Q3 (Objective 3.1 — LLM-as-a-Judge Bias)
When using an LLM-as-a-Judge to compare Agent A vs. Agent B side-by-side on 200 queries, you notice the judge picks whichever answer is placed in "Position A" 70% of the time and favors longer answers even when they contain fluff. How do you mitigate these biases?

- A) Remove the judge rubric so the judge uses intuition
- B) Run **position-swapped pairwise evaluation** (`(A, B)` and `(B, A)`), use a crisp rubric penalizing unsupported verbosity, and calibrate judge scores against a human SME-labeled subset
- C) Always put the new model in Position A
- D) Use a smaller 1B model as the judge

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Swapping presentation order cancels **position bias**; explicit rubric criteria counter **verbosity bias**; and calibrating against human SME labels (e.g., Cohen's Kappa) verifies the judge aligns with human judgment.
</details>

---

### Q4 (Objective 3.2 — Stratified Comparison & Masked Regressions)
After upgrading an agent's prompt, overall benchmark accuracy increases from 84% to 86%. Before approving the PR, your CI report shows a breakdown: Simple FAQs rose from 85% → 92%, while Multi-Hop Tool Tasks dropped from 82% → 71%. What should you do?

- A) Deploy immediately because overall accuracy improved by +2%
- B) **Block deployment**—the aggregate gain masked a severe -11% regression on multi-hop tool tasks; inspect pairwise win/loss diffs on the multi-hop slice and fix or route separately
- C) Delete the multi-hop slice from the benchmark
- D) Raise LLM temperature to 0.9

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Aggregate averages frequently mask critical per-slice regressions (Simpson's Paradox). CI regression gates should enforce minimum thresholds across **every** stratified task category, not just the global mean.
</details>

---

### Q5 (Objective 3.2 — `pass@k` vs. `pass^k`)
A financial compliance agent must execute a 5-step audit workflow reliably every single time it runs in production. Why is **`pass^k`** (e.g., `pass^3`) a more informative production reliability metric than `pass@k`?

- A) `pass^k` measures whether the agent succeeds on **all $k$ consecutive trials** (consistency), whereas `pass@k` only measures if it got lucky **at least once** in $k$ attempts
- B) `pass^k` is always higher than `pass@k`
- C) `pass@k` cannot be computed for tool-calling agents
- D) `pass^k` measures GPU memory utilization

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
`pass@k` measures capability ceiling (at least 1 success in $k$ tries), while **`pass^k`** measures consistency (succeeding all $k$ times)—crucial for enterprise SLAs where sporadic failures are unacceptable.
</details>

---

### Q6 (Objective 3.3 — Structured Feedback & Data Flywheel)
Your team wants to automatically fine-tune its production agent every night directly on raw thumbs-down user comments. What are the two biggest risks of this approach, and what is the NVIDIA Data Flywheel best practice?

- A) Fine-tuning is too fast; slow it down with sleep timers
- B) **Feedback poisoning / noisy labels** and **PII leakage**; instead, curate/deduplicate and scrub PII (**NeMo Curator**), validate preference pairs with SMEs/judges, fine-tune via **NeMo Customizer**, and gate promotion on offline **NeMo Evaluator / `nat eval`** benchmarks
- C) Thumbs-down comments have too few tokens for LoRA
- D) Users always prefer untuned models

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Never auto-train on raw unvetted user feedback—it risks PII leakage, adversarial feedback poisoning, and catastrophic regressions. NVIDIA's **Data Flywheel** curates/scrubs data (NeMo Curator), trains (NeMo Customizer), and gates promotion with automated offline evaluation before redeploying NIMs.
</details>

---

### Q7 (Objective 3.4 — Decoding Parameters for Tool Calling)
Your ReAct agent frequently outputs broken JSON arguments and occasionally invents fake `Observation:` text before the tool even executes. Which decoding parameter configuration directly fixes both issues?

- A) `temperature=0.9`, `frequency_penalty=1.0`, `max_tokens=100`
- B) `temperature=0.0`, `frequency_penalty=0.0`, appropriate `max_tokens`, native JSON Schema / guided decoding, and explicit `stop=["Observation:"]` (if text-parsed)
- C) `top_p=0.1`, `presence_penalty=1.5`
- D) Remove all system prompts

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Low temperature (`0.0`) and zero frequency penalty preserve valid JSON syntax; explicit `stop` sequences (or native JSON tool calling) prevent the model from hallucinating fake `Observation:` blocks.
</details>

---

### Q8 (Objective 3.4 & 3.5 — Retrieval Reranking Trade-Off)
Passing `top_k=30` raw chunks from a vector DB into a 70B NIM causes 3.8s TTFT and frequent "Lost in the Middle" errors. Reducing directly to `top_k=3` cuts latency but drops Recall from 0.92 to 0.68. What is the standard NVIDIA-recommended fix?

- A) Keep `top_k=30` and buy 10× more GPUs
- B) Retrieve broadly (`top_k=25–30`) and insert a cross-encoder **NVIDIA NeMo Retriever Rerank NIM** to select the best `top_n=3–5` chunks for the LLM
- C) Truncate each chunk to 20 characters
- D) Disable vector search completely

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Two-stage retrieval (**wide recall `top_k=25–30` → NeMo Retriever Rerank NIM → `top_n=3–5`**) preserves high recall while giving the LLM a compact, high-precision context window—improving *both* accuracy and TTFT latency.
</details>

---

### Q9 (Objective 3.5 — Span-Level Bottleneck Analysis)
End-to-end p95 latency for your agent is 9.2 seconds (SLA is 3.0s). Profiling with **NVIDIA NeMo Agent Toolkit** shows: LLM calls total 1.1s across 2 spans, while 3 sequential REST API tool calls take 2.7s each (8.1s total). What is the highest-impact optimization?

- A) Quantize the LLM from FP16 to INT4
- B) **Parallelize the 3 independent tool calls** (`asyncio` / parallel fan-out) and add caching for repeated lookups—cutting tool wall-clock time from 8.1s to ~2.7s
- C) Shorten the system prompt by 100 tokens
- D) Switch to a smaller embedding model

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
By Amdahl's Law, 88% of latency (8.1s / 9.2s) sits in sequential external tool calls, not the LLM! Parallelizing independent tool calls and caching cuts total latency dramatically, whereas quantizing a 1.1s LLM saves at most ~0.4s.
</details>

---

### Q10 (Objective 3.1–3.5 — NVIDIA NeMo Agent Toolkit)
Which combination of capabilities does **NVIDIA NeMo Agent Toolkit (NAT)** provide out of the box for evaluation and tuning?

- A) Only GPU driver installation
- B) Declarative YAML workflow configs, offline evaluation (`nat eval`), token/latency span profiling (`profiler`), automated hyperparameter/prompt optimization (`optimizer`), and observability exporters (Phoenix, LangSmith, Weave, Langfuse)
- C) Only image rendering and ray tracing
- D) Only static code linting

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**NVIDIA NeMo Agent Toolkit** unifies YAML-configured multi-framework workflows with `nat eval`, granular token/latency profiling, automated hyperparameter/prompt optimization, and OpenTelemetry exporters to Phoenix, LangSmith, Weave, and Langfuse.
</details>
