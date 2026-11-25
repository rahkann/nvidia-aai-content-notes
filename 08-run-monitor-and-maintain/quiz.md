# Domain 08 — Practice Quiz: Run, Monitor, and Maintain

10 scenario-based questions styled after the **NVIDIA-Certified Professional: Agentic AI (NCP-AAI)** exam, covering Objectives `8.1`–`8.5`.

---

### Q1 (Objective 8.1 & 8.4 — Data Drift vs. Concept Drift & PSI)
Your monitoring dashboard computes a **Population Stability Index (PSI) of `0.34`** on incoming user query lengths and topic embeddings compared to the deployment baseline. What does this indicate, and what should happen next?

- A) `PSI = 0.34` means the system is completely stable
- B) **`PSI > 0.25` indicates significant Data Drift (covariate shift)**; sample live traces into the evaluation dataset, inspect functional quality (faithfulness/tool accuracy), and trigger targeted tuning or ETL/index refresh
- C) `PSI = 0.34` means a GPU fan failed
- D) Immediately delete the vector database

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Per NVIDIA's ML Production Monitoring guide, PSI thresholds are `< 0.1` (stable), `0.1–0.25` (moderate shift—investigate), and **`> 0.25` (significant distribution shift—take action)**.
</details>

---

### Q2 (Objective 8.1 — Concept Drift vs. Data Drift)
Input query topics and lengths remain completely unchanged (`PSI = 0.04`), yet human fraud analysts report the agent's fraud-approval accuracy dropped from 93% to 74% over the past month because attackers invented a brand-new social-engineering pattern. What kind of drift is this?

- A) Hardware thermal throttling
- B) **Concept Drift** (the underlying relationship $P(Y|X)$ changed even though input distribution $P(X)$ stayed stable—caught via ground-truth/SME feedback rather than input distribution stats alone)
- C) Container image drift
- D) Network jitter

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**Concept drift** occurs when $P(Y|X)$ changes while $P(X)$ appears stable. Because input-only metrics like PSI don't see it, catching concept drift requires ground-truth labels, SME annotation queues, and online quality audits.
</details>

---

### Q3 (Objective 8.2 — TensorRT-LLM Multi-GPU NCCL Hang)
After deploying a 2-GPU tensor-parallel TensorRT-LLM container in Kubernetes, pods freeze indefinitely during warmup with Rank 0 at 100% GPU util and Rank 1 at 0%. What is the #1 root cause and diagnostic command?

- A) The prompt is too short
- B) **Insufficient `/dev/shm` shared memory** (default 64MB) or broken NCCL P2P; allocate larger shared memory (`emptyDir: {medium: Memory, sizeLimit: 16Gi}` / `--shm-size=16g`) and diagnose with `NCCL_DEBUG=INFO`
- C) Set `temperature=0.5`
- D) Disable Prometheus scraping

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Per TensorRT-LLM's troubleshooting guide, multi-GPU NCCL hangs in containers are most commonly caused by tiny default `/dev/shm` or P2P topology misconfiguration—resolved by increasing `/dev/shm` and inspecting `NCCL_DEBUG=INFO`.
</details>

---

### Q4 (Objective 8.2 — TensorRT-LLM Engine Version Mismatch)
A CI pipeline compiles a TensorRT-LLM `.engine` on an **A100** runner with TRT-LLM `v0.12` and mounts it onto an **H100** production cluster running TRT-LLM `v0.16`, causing immediate startup crashes. Why?

- A) H100 GPUs cannot run TensorRT-LLM
- B) TensorRT-LLM `.engine` files are **strictly coupled to exact GPU architecture, CUDA, and TRT-LLM version**; always compile engines inside the exact matching runtime container targeting the production GPU architecture (or let NIM auto-select the matching profile)
- C) The JSON prompt had a trailing comma
- D) Prometheus was scraping too fast

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Compiled TensorRT-LLM engines are not portable across GPU architectures (Ampere vs. Hopper) or TRT-LLM library versions. Build on matching hardware/runtime versions or use NVIDIA NIM's hardware-matched engine profiles.
</details>

---

### Q5 (Objective 8.2 — Distributed Tracing Hierarchy)
In LangSmith / OpenTelemetry observability for an agentic app, how do **Projects, Traces, Runs (Spans), and Feedback** relate?

- A) A **Project** groups **Traces** (end-to-end requests); each Trace contains a tree of **Runs/Spans** (individual LLM, retriever, or tool calls); **Feedback** (user ratings or LLM-judge scores) attaches directly to Runs/Traces
- B) A Run contains multiple Projects
- C) Feedback is stored completely separate from Trace IDs
- D) Traces only log HTTP 200 status codes

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
`Project → Trace (end-to-end request) → Runs/Spans (individual LLM/tool/RAG steps) + attached Feedback` is the standard observability data model across LangSmith, Arize Phoenix, and OpenTelemetry.
</details>

---

### Q6 (Objective 8.3 — Rate-Limited Continuous Benchmarking)
Your nightly CI job runs 1,000 evaluation prompts simultaneously against a shared NIM endpoint, causing a storm of `HTTP 429 Too Many Requests` errors and ruining both benchmark scores and live user latency. How do you fix this?

- A) Delete 990 benchmark prompts
- B) Configure **`max_concurrency` rate limiting + exponential backoff** in the eval runner (LangSmith / `nat eval`) and target an isolated staging NIM pool
- C) Turn off rate limiting on production endpoints
- D) Skip evaluation entirely

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Evaluation pipelines must enforce concurrency/rate limits (`max_concurrency`, backoff) and ideally run against isolated staging endpoints so benchmarking never throttles or degrades live traffic.
</details>

---

### Q7 (Objective 8.3 — Safe Promotion Strategy)
You have a promising new `v2.1` agent configuration that passed offline `nat eval`. Before exposing live customers to it, you want to evaluate how `v2.1` behaves on real production traffic with **zero user impact**. Which rollout pattern should you run first?

- A) Big-bang 100% cutover
- B) **Shadow (Dark Launch) Deployment** (mirror live inputs asynchronously to `v2.1`, score outputs offline against `v2.0`), followed by a progressive **Canary** rollout (5% → 25% → 100%)
- C) Delete `v2.0` immediately
- D) Run only on synthetic mock data forever

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**Shadow mode** tests candidate agents against real live traffic with zero user risk, after which a progressive **Canary** rollout validates live user experience with fast auto-rollback.
</details>

---

### Q8 (Objective 8.4 — Automated Maintenance & Rollback Safety)
An automated retraining pipeline finishes fine-tuning a new LoRA adapter triggered by `PSI > 0.25`. Should it automatically push the adapter to 100% of production traffic immediately?

- A) Yes, full automation means zero gates
- B) **No**—every automated tuning/retraining output must be versioned in an immutable release bundle, pass **offline CI evaluation + safety red-team gates**, and roll out via **Canary** with instant rollback capability
- C) Only if it finished on a Friday evening
- D) Retraining never requires evaluation

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Automated maintenance pipelines must always be **gated** by versioned artifacts, offline regression + safety evals, and canary promotion—never blind 100% auto-deploy.
</details>

---

### Q9 (Objective 8.5 — Instant Blast-Radius Containment)
In production, an external billing API starts returning corrupted negative totals, causing your support agent to mistakenly promise huge refunds. What operational mechanism lets on-call engineers stop the damage in **< 10 seconds** without waiting for a full code build and redeploy?

- A) Retraining the 70B LLM
- B) **Runtime Kill Switches / Feature Flags** (instantly disabling the `issue_refund` tool or flipping it to HITL-approval-only mode) paired with circuit breakers
- C) Rebooting all Kubernetes worker nodes
- D) Clearing Grafana dashboards

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Feature flags / tool kill switches allow immediate blast-radius containment (disabling a specific tool or enforcing mandatory HITL review) in seconds while the upstream API is repaired.
</details>

---

### Q10 (Objective 8.1 & 8.2 — Operational vs. Functional Monitoring)
Which pair correctly distinguishes **Operational Monitoring** from **Functional Monitoring** for a production Agentic AI system?

- A) Operational = GPU util, p95 TTFT, 5xx rate, token spend; Functional = Faithfulness, Tool accuracy, Guardrail trigger rate, Data/Concept Drift (PSI/KS)
- B) Operational = Faithfulness; Functional = GPU temperature
- C) They are identical terms
- D) Functional monitoring only applies during offline training

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
**Operational monitoring** tracks system health, latency, errors, GPU telemetry, and cost; **Functional monitoring** tracks ML/agent behavior, data quality, drift (PSI/KS), grounding, and decision accuracy.
</details>
