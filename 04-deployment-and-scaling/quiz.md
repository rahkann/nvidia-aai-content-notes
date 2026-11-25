# Domain 04 — Practice Quiz: Deployment and Scaling

10 scenario-based questions styled after the **NVIDIA-Certified Professional: Agentic AI (NCP-AAI)** exam, covering Objectives `4.1`–`4.5`.

---

### Q1 (Objective 4.4 — Custom-Metrics HPA on Kubernetes)
Your Triton + TensorRT-LLM deployment on Kubernetes is configured with a standard CPU-based Horizontal Pod Autoscaler (`targetCPUUtilizationPercentage: 70`). During peak traffic, p95 latency spikes to 12 seconds, yet Kubernetes never scales out new pods. Why, and how do you fix it?

- A) Kubernetes HPA cannot scale Deployments
- B) CPU utilization stays low while the GPU inference queue is saturated; configure **Prometheus + Triton / DCGM Exporter** custom metrics (e.g., `nv_inference_queue_duration_us` or active queue length) to drive HPA
- C) Increase the CPU limit on each pod
- D) Disable readiness probes

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Per NVIDIA's *Scaling LLMs with Triton and TensorRT-LLM on Kubernetes* blueprint, CPU utilization stays flat under heavy GPU inference load. Wire HPA to custom Prometheus metrics from Triton (queue duration / pending requests) and DCGM Exporter.
</details>

---

### Q2 (Objective 4.4 — MIG vs. GPU Time-Slicing)
You must host four isolated customer-facing microservices (Embedding NIM, Reranker NIM, Guardrails classifier, and an 8B Router NIM) on a single 80GB H100 GPU in production, and guarantee that an OOM crash in one service can **never** impact the others. Which NVIDIA GPU sharing feature should you use?

- A) GPU Time-Slicing
- B) **MIG (Multi-Instance GPU)** hardware partitioning
- C) Docker Compose `--scale`
- D) Shared host IPC memory

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**MIG** physically partitions an A100/H100/B200 into up to 7 isolated GPU Instances with dedicated VRAM, L2 cache, and fault isolation. **Time-Slicing** is software-level multiplexing with *no* memory or fault isolation—an OOM in one pod can crash co-located pods.
</details>

---

### Q3 (Objective 4.3 — Prefill vs. Decode Bottlenecks)
Profiling a TensorRT-LLM deployment with **NVIDIA Nsight Systems** shows that during token generation (**decode**), Tensor Core compute utilization is low while **GPU HBM DRAM read bandwidth is saturated near 100%**, causing high Inter-Token Latency (ITL). Which optimization directly relieves this bottleneck?

- A) Increase prompt length
- B) Apply **FP8 (or INT4 AWQ) quantization** to halve/quarter weight & KV-cache memory bandwidth reads per decode step
- C) Add more CPU cores to the client
- D) Turn off Paged KV Cache

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
The **decode** phase is **memory-bandwidth-bound** (reading model weights + KV cache from HBM for every generated token). Quantizing from FP16/BF16 to **FP8** (or INT4) cuts memory traffic in half (or more), directly reducing ITL and raising throughput.
</details>

---

### Q4 (Objective 4.3 — Benchmarking Metrics & Tools)
Which NVIDIA client-side tool is specifically designed to sweep concurrency loads against an LLM endpoint and measure **TTFT, ITL, token throughput (TPS), and RPS**?

- A) `nvidia-smi`
- B) **NVIDIA GenAI-Perf** (part of DGX Cloud Benchmarking / Triton tooling)
- C) `helm lint`
- D) `git bisect`

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**NVIDIA GenAI-Perf** measures LLM-specific serving KPIs (**TTFT, ITL, TPS, RPS**) across concurrency sweeps to plot latency-vs-throughput Pareto curves across precisions (BF16, FP8, FP4).
</details>

---

### Q5 (Objective 4.1 & 4.4 — Fast Pod Scale-Out & Probes)
A 70B TensorRT-LLM NIM pod takes 90 seconds to load weights into GPU VRAM, but Kubernetes repeatedly kills and restarts it after 30 seconds (`CrashLoopBackOff`), and newly scaled pods take 10 minutes because they recompile TRT-LLM engines from scratch. What are the two fixes?

- A) Remove all health probes and disable HPA
- B) Add a Kubernetes **`startupProbe`** with sufficient startup budget (keeping `readinessProbe` on `/v2/health/ready`) and mount **pre-built TensorRT-LLM engines** on fast shared persistent storage
- C) Switch to a single CPU container
- D) Set `imagePullPolicy: Always`

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
A `startupProbe` prevents `livenessProbe` from killing slow-loading GPU containers during weight load, while mounting pre-compiled TensorRT-LLM engines on shared PV/NVMe eliminates engine compilation time on every scale-out event.
</details>

---

### Q6 (Objective 4.2 — GPU Telemetry on Kubernetes)
Which component deployed by the **NVIDIA GPU Operator** scrapes low-level GPU hardware metrics (utilization, framebuffer memory, temperature, power, XID errors) and exposes them on port `9400` for **Kube-Prometheus** via a `ServiceMonitor`?

- A) `kube-proxy`
- B) **NVIDIA DCGM Exporter**
- C) `coredns`
- D) `etcd`

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**NVIDIA DCGM Exporter** runs as a DaemonSet (managed by the GPU Operator), collects GPU telemetry via DCGM, exposes `/metrics` on port `9400`, and is auto-discovered by Kube-Prometheus via a `ServiceMonitor` CRD.
</details>

---

### Q7 (Objective 4.3 — Memory Management & Concurrency)
Under 64 concurrent users, your LLM server hits Out-Of-Memory (OOM) errors even though average prompt lengths are short, because static contiguous KV-cache reservations waste >50% of VRAM. Which TensorRT-LLM feature resolves this?

- A) Disable batching
- B) **Paged KV Cache** (allocating KV memory in fixed-size non-contiguous logical blocks, enabling higher concurrency and prefix caching)
- C) Set `temperature=0.0`
- D) Increase `max_tokens`

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**Paged KV Cache** eliminates contiguous VRAM fragmentation by managing KV states in fixed-size logical blocks, significantly increasing safe concurrent user capacity and enabling KV-cache prefix reuse.
</details>

---

### Q8 (Objective 4.4 — Load Balancing for Multi-Turn Agents)
In a multi-turn ReAct agent deployment with 4 Triton/NIM replicas, standard round-robin load balancing forces every turn to hit a different GPU pod, causing full prefill recomputation of the 4,000-token system prompt + conversation history on every step. What load-balancing strategy fixes this?

- A) Random DNS load balancing
- B) **Prefix-Aware / Session-Aware L7 Load Balancing** (routing turns with the same conversation/prefix to the replica holding the warm KV-cache blocks)
- C) Setting `minReplicas: 1`
- D) Disabling HTTP keep-alive

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**Prefix-aware / session-aware routing** (as used in NVIDIA Dynamo) directs multi-turn agent requests to the replica that already has the shared prefix cached in its Paged KV Cache, slashing TTFT and redundant prefill compute.
</details>

---

### Q9 (Objective 4.5 — Cost Optimization Without Breaking HA)
An interactive customer-service agent has predictable daytime peaks (10× traffic) and quiet overnight hours, with a strict 99.95% uptime SLA and <2s TTFT. Which scaling & capacity strategy best optimizes cost *without* risking availability?

- A) Scale GPU replicas to `minReplicas: 0` overnight to save 100% of idle cost
- B) Keep a **warm multi-AZ baseline** (`minReplicas >= 2` on reserved/on-demand GPUs + PDB), route simple turns to **8B NIMs on MIG slices**, and elastically scale out daytime burst replicas via Prometheus HPA
- C) Run 100% of replicas on a single spot GPU instance
- D) Provision peak 10× capacity 24/7 with no autoscaling

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Scaling interactive GPU pods to zero causes multi-minute cold-start outages; a single spot instance violates HA. Combining a warm multi-AZ baseline + MIG/8B dynamic routing + elastic HPA scale-out balances TCO and 99.95% HA.
</details>

---

### Q10 (Objective 4.2 — AgentOps CI/CD Versioning)
A production agent's accuracy suddenly drops overnight even though no Python code was deployed. Investigation reveals the Kubernetes Deployment referenced `nvcr.io/nim/meta/llama-3.1-70b-instruct:latest` and a pod restart pulled a newer image with slightly altered tool-calling behavior. Which MLOps practice prevents this?

- A) Disable Kubernetes pod restarts
- B) **Pin immutable container image digests/versions** (never `:latest`), version prompts/YAML configs in Git, and promote updates only after passing offline CI evals (`nat eval`) and canary rollouts
- C) Turn off Prometheus monitoring
- D) Run agents on developers' laptops

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Immutable artifact pinning (exact container digests + versioned prompts/configs/indexes) combined with CI eval gates (`nat eval`) and canary rollouts prevents silent unverified production drift.
</details>
