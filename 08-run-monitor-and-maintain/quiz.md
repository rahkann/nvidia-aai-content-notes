# Domain 08 — Practice Quiz: Run, Monitor, and Maintain

18 scenario-based questions styled after the **NVIDIA-Certified Professional: Agentic AI (NCP-AAI)** exam, covering Objectives `8.1`–`8.5`.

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

---

### Q11 (Objective 8.1 — Enterprise AI Factory Performance Observability)
A global logistics firm is scaling a multi-service agentic platform on an NVIDIA Enterprise AI Factory and needs granular visibility into latency spikes and resource bottlenecks across every stage of execution. Which two observability practices provide detailed insight into end-to-end system performance? **(Choose two.)**

- A) Granular model and application-level distributed tracing to pinpoint execution bottlenecks across reasoning, retrieval, and tool calls.
- B) Aggregating unstructured event logs in a central log store to record system notices.
- C) Continuous telemetry collection of key operational metrics via OpenTelemetry (OTEL).
- D) Using the agents' model and dataset artifact repository as the storage layer for runtime performance metrics.

<details>
<summary>Answer & Rationale</summary>

**Correct: A, C**  
**Granular model and application distributed tracing (A)** paired with **continuous OpenTelemetry (OTEL) metrics collection (C)** exposes end-to-end performance bottlenecks and real-time operational signals across the full AI Factory pipeline—from prompt ingestion and retrieval through tool execution, model serving, and response delivery.

- **B (Incorrect):** Centralized event logging captures point-in-time notices but lacks the causal span hierarchy and precise timing relationships required to isolate distributed performance bottlenecks.
- **D (Incorrect):** An artifact repository versions model weights, engines, and datasets—it is not a runtime observability or telemetry store.
</details>

---

### Q12 (Objective 8.2 — Diagnosing Multi-Agent Coordination & Synchronization Failures)
A supply-chain orchestration platform relies on collaborating autonomous agents to coordinate warehouse routing and carrier dispatch. Operations engineers suspect that planning handoffs and shared state updates are drifting out of sync under production load. Which diagnostic strategy best uncovers these state management and synchronization failures?

- A) Inspect each agent's outputs in isolation to verify that individual sub-tasks return valid local results.
- B) Implement distributed state tracing across all agents, measure state-transition timing, evaluate inter-agent communication overhead, and validate synchronization accuracy.
- C) Re-examine coordination protocols during architecture design reviews and run offline workflow simulations on synthetic cases.
- D) Monitor aggregate dispatch throughput and daily task-completion rates to identify broader operational trends.

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Multi-agent coordination bugs are **temporal and distributed**—isolating state management and planning synchronization issues requires **distributed state tracing across agents, transition timing analysis, communication overhead measurement, and synchronization accuracy verification**.

- **A (Incorrect):** Auditing individual agent outputs confirms local correctness but misses emergent race conditions and cross-agent handoff failures.
- **C (Incorrect):** Design-time reviews and synthetic simulations rarely reproduce real production concurrency, network jitter, and timing contention.
- **D (Incorrect):** Aggregate throughput and completion metrics signal *that* performance degraded, not *where* or *why* state synchronization broke down.
</details>

---

### Q13 (Objective 8.2 — Diagnosing Empty Responses Under Heavy Load)
During a flash-sale traffic surge, an e-commerce shopping assistant agent intermittently returns blank responses to customers. Which system-level telemetry is most valuable for pinpointing the root cause?

- A) Average count of parameters passed to tool functions per user session
- B) Cosine similarity cutoffs configured in the vector search index
- C) GPU memory utilization alongside server-side inference engine logs
- D) Longitudinal rate of flagged prompt-injection attempts

<details>
<summary>Answer & Rationale</summary>

**Correct: C**  
Intermittent blank responses under peak concurrency typically point to serving-layer failures—such as GPU out-of-memory (OOM) errors, exhausted inference queues, or runtime crashes—making **GPU memory utilization and server-side inference logs** the highest-signal diagnostic source.

- **A (Incorrect):** Tool parameter counts reflect function-calling structure rather than load-induced serving failures.
- **B (Incorrect):** Vector similarity cutoffs govern retrieval recall/precision, not inference server stability under traffic spikes.
- **D (Incorrect):** Prompt-injection rates measure adversarial security activity, not compute or memory exhaustion.
</details>

---

### Q14 (Objective 8.1 & 8.4 — Real-Time Alerting, Model Versioning & Rollback on NVIDIA Stack)
An AI architect at a commercial aviation maintenance provider operates an agentic diagnostics platform that inspects sensor telemetry and maintenance records. The platform must monitor model and system health in real time, trigger immediate alerts on anomalies or failures, maintain strict version control and rollback for diagnostic models, and provide transparent visibility into agent behavior during safety-critical workflows. Which NVIDIA stack operational approach best satisfies these requirements?

- A) Package each agent in NIM with periodic cron-based health probes, and handle rollbacks by manually swapping prebuilt container images.
- B) Compile all models with TensorRT and rely on scheduled manual log inspections and custom shell scripts to catch anomalies and revert versions.
- C) Serve agent models on NVIDIA Triton Inference Server integrated with Prometheus and Grafana for real-time performance alerting, and manage model versions and rollbacks through NGC and the Triton model repository.
- D) Expose agents behind stateless NVIDIA API endpoints, track behavior through raw application logs, and version diagnostic models in a Git script repository.

<details>
<summary>Answer & Rationale</summary>

**Correct: C**  
**NVIDIA Triton Inference Server paired with Prometheus and Grafana** delivers continuous real-time metrics and automated anomaly alerting, while **NGC and the Triton model repository** provide structured, auditable model versioning and rapid rollback.

- **A (Incorrect):** Cron-based health probes are too coarse and delayed for real-time anomaly detection in safety-critical diagnostics.
- **B (Incorrect):** Manual log reviews and ad-hoc shell scripts cannot provide automated real-time alerting or reliable, auditable lifecycle governance.
- **D (Incorrect):** Raw application logs lack structured real-time metric alerting, and Git script repositories are not designed for managing versioned model binaries and serving rollbacks.
</details>

---

### Q15 (Objective 8.2 — First Diagnostic Step for Inconsistent Structured Categorization)
After launching an IT service-desk triage agent, support leads notice that incoming incident tickets are intermittently assigned inconsistent priority and category labels. What is the most appropriate first step to diagnose the problem?

- A) Lower the model's sampling temperature in the prompt configuration to enforce stricter determinism
- B) Collect additional labeled incident records and fine-tune the underlying language model
- C) Configure the orchestrator to wipe agent session memory after every ticket interaction
- D) Inspect the tool call inputs and returned outputs recorded in recent session logs

<details>
<summary>Answer & Rationale</summary>

**Correct: D**  
Reviewing **tool call inputs and returned outputs in recent session logs** is the fastest, lowest-cost, highest-signal first step—immediately revealing whether inconsistencies stem from malformed ticket payloads, schema mismatches, or upstream tool errors before altering model parameters or retraining.

- **A (Incorrect):** Adjusting temperature guesses at a generation cause before confirming whether input data or tool responses are consistent.
- **B (Incorrect):** Fine-tuning is expensive and premature prior to ruling out integration, schema, or data-pipeline defects.
- **C (Incorrect):** Clearing session memory discards conversational state without diagnosing why categorization is inconsistent.
</details>

---

### Q16 (Objective 8.2 — Diagnosing Declining Troubleshooting Accuracy via Tool-Use Logs)
A SaaS company operates a cloud-infrastructure support agent that assists engineers with configuration errors. Over the past month, customer ratings show steadily worsening accuracy—particularly on recently released platform features. Which monitoring practice is best suited to uncover the root cause?

- A) Track output token counts across user sessions to spot anomalous generation lengths
- B) Inspect inference-time logs of tool invocation frequencies and tool error rates
- C) Measure week-over-week changes in average incoming prompt length to evaluate query complexity
- D) Automate a weekly full redeployment of the agent container to keep the model state fresh

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Degrading accuracy on newer features commonly arises from **failing external tools, broken API integrations, or stale retrieval endpoints**—**inspecting inference-time logs of tool invocation frequencies and error rates** directly surfaces those runtime failures.

- **A & C (Incorrect):** Output token counts and average prompt lengths measure verbosity and input size, not the functional cause of declining troubleshooting accuracy.
- **D (Incorrect):** Scheduled weekly redeployments blindly restart stateless containers without diagnosing why accuracy is dropping.
</details>

---

### Q17 (Objective 8.1 & 8.4 — Centralized Monitoring & Automated Rollback for Global Deployments)
A multinational hospitality group is deploying AI concierge and booking agents across data centers in North America, Europe, and APAC. To guarantee high availability and consistent lifecycle control across every region, which operational architecture is most effective?

- A) Implement centralized observability paired with automated CI/CD deployment pipelines to monitor fleet health, roll out updates, and execute rollbacks uniformly across all regions
- B) Assign a 24/7 operations desk to manually inspect agent logs and restart stalled instances to keep humans directly involved in the data flywheel
- C) Restrict health audits and agent updates to an annual maintenance window to minimize operational churn across environments
- D) Equip each regional cluster with independent monitoring stacks and manual update procedures to maximize local autonomy

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
**Centralized observability combined with automated deployment and rollback pipelines** ensures unified fleet-wide visibility and consistent, repeatable release management across global regions.

- **B (Incorrect):** Manual log monitoring and manual restarts do not scale reliably across distributed global deployments.
- **C (Incorrect):** Annual maintenance windows leave production agents exposed to prolonged drift, bugs, and security risks.
- **D (Incorrect):** Siloed regional monitoring tools and manual updates introduce configuration drift and operational inconsistency.
</details>

---

### Q18 (Objective 8.1 & 8.2 — Fleet-Scale Safety-Critical Observability on NVIDIA Stack)
An autonomous industrial robotics company operates a multi-agent AI fleet across automated ports to process real-time LiDAR and camera streams, execute navigation decisions, and coordinate with cloud dispatch. The engineering team requires fleet-wide observability to track GPU utilization, inference latency, and memory consumption, correlate performance against site conditions and workload spikes, and anticipate safety issues before failures occur. Which monitoring approach BEST meets these fleet-scale, safety-critical requirements?

- A) Deploy NVIDIA NIM microservices with Prometheus integration, NVIDIA Nsight Systems profiling, and Kubernetes-native monitoring to deliver granular GPU metrics, deep inference profiling, and container orchestration visibility across the entire fleet.
- B) Set up application-layer observability using distributed tracing, synthetic probes, and custom dashboards to track service dependencies and request flows across the fleet.
- C) Adopt a general-purpose enterprise APM suite with dynamic baselines, automated root-cause correlation, and fleet-management connectors to oversee thousands of robotic units.
- D) Roll out standard OpenTelemetry pipelines combined with ML-based anomaly detection, custom visualizers, and automated alerts for proactive operational maintenance.

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
**NVIDIA NIM microservices + Prometheus integration + NVIDIA Nsight Systems profiling + Kubernetes-native monitoring** provides full-stack coverage—combining hardware-level GPU utilization/memory telemetry, inference latency metrics, deep kernel/runtime profiling, and cluster orchestration health across the fleet.

- **B, C, D (Incorrect):** Generic application-layer telemetry or standard APM suites lack NVIDIA-native GPU hardware and inference profiling (NIM + Nsight Systems + Kubernetes GPU metrics) needed for safety-critical GPU fleets.
</details>
