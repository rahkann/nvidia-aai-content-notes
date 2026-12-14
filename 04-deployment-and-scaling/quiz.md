# Domain 04 — Practice Quiz: Deployment and Scaling

26 scenario-based questions styled after the **NVIDIA-Certified Professional: Agentic AI (NCP-AAI)** exam, covering Objectives `4.1`–`4.5`.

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

---

### Q11 (Objective 4.5 — Cost-Optimized Scaling & Dynamic LLM Routing)
A telecommunications provider is building an AI-powered subscriber support platform that handles everything from routine billing lookups to multi-step network troubleshooting and custom plan recommendations. Traffic fluctuates sharply during service disruptions and promotional campaigns. Routine inquiries make up most of the volume and require light compute, whereas complex diagnostics demand deeper reasoning. The engineering team needs to minimize infrastructure spend while preserving response quality across all tiers. Which scaling architecture delivers the MOST cost-optimized solution for this mixed-complexity, variable-traffic workload?

- A) Serve all agent tasks through a single large NVIDIA NIM model on high-capacity GPUs, using auto-scaling that keeps uniform resource allocation across every traffic tier.
- B) Run specialized NVIDIA NIM microservices on CPU-only auto-scaling nodes to cut hardware expenses, accepting slower inference latency in exchange for lower compute bills.
- C) Deploy specialized NVIDIA NIM microservices behind an LLM router that dispatches requests to appropriately sized models based on query complexity, paired with auto-scaling that scales each model tier independently.
- D) Provision multiple NVIDIA NIM microservices running identical flagship models across all GPUs, enabling auto-scaling without differentiating request complexity or dynamically selecting models.

<details>
<summary>Answer & Rationale</summary>

**Correct: C**  
Directing routine billing lookups to smaller, cheaper models and reserving larger reasoning models for complex diagnostics achieves the best cost-to-quality ratio, while **independent per-tier scaling** prevents overprovisioning across the fleet. Keeping routing in an explicit control plane also preserves observability of the agent's execution path. On Kubernetes, **NVIDIA NIM microservices** and the **NIM Operator** integrate with **Triton** serving primitives and **Prometheus-exported GPU and inference metrics**.

- **A (Incorrect):** Routing every simple query through a single large model wastes GPU capacity and inflates costs on mixed-complexity workloads.
- **B (Incorrect):** CPU-only inference cannot satisfy real-time latency expectations for complex diagnostic reasoning.
- **D (Incorrect):** Running identical flagship models without complexity-based routing overprovisions simple traffic and eliminates cost differentiation.
</details>

---

### Q12 (Objective 4.4 — Multi-Zone Kubernetes GPU Scaling & DCGM Monitoring)
You are deploying a multi-agent live-events ticketing concierge on Kubernetes backed by NVIDIA GPU nodes and Triton Inference Server. Request volume surges abruptly whenever major concert or sports tickets go on sale. Your SLA mandates sub-100ms response latency, zero downtime, elastic GPU scaling, and end-to-end observability. Which Kubernetes deployment configuration best meets these reliability, latency, and cost goals?

- A) Create a single mixed GPU node pool with Cluster Autoscaler `min=0`, autoscale on network throughput, observe via `metrics-server` and container logs, and omit readiness probes to accelerate pod startup.
- B) Run GPU pods on on-demand nodes in a single availability zone, turn off Cluster Autoscaler, keep a fixed pod replica count sized for bursts, autoscale on CPU utilization, and rely on default health checks.
- C) Run GPU pods across a multi-zone node pool supporting mixed GPU types, configure Cluster Autoscaler and Horizontal Pod Autoscaler driven by Prometheus GPU and latency metrics, and monitor with NVIDIA DCGM and Grafana.
- D) Provision spot-only GPU node pools across zones with a capped Cluster Autoscaler, scale pods based on memory consumption, and rely on cluster events and pod logs for monitoring.

<details>
<summary>Answer & Rationale</summary>

**Correct: C**  
Meeting `<100ms` latency and zero downtime during sudden ticket-drop bursts requires **multi-zone GPU node pools**, **Cluster Autoscaler + HPA driven by Prometheus GPU and latency metrics**, proper readiness/health checks, and **NVIDIA DCGM + Grafana** telemetry.

- **A (Incorrect):** Network throughput poorly reflects GPU inference saturation, `min=0` introduces cold-start delays, and omitting readiness probes exposes unready pods to live traffic (breaking zero downtime).
- **B (Incorrect):** Single-zone fixed replicas without Cluster Autoscaler are neither resilient nor cost-efficient for bursts, and CPU usage fails to reflect GPU inference load.
- **D (Incorrect):** Spot-only nodes can be reclaimed abruptly (violating zero downtime), and memory usage is an unreliable trigger for GPU inference scaling.
</details>

---

### Q13 (Objective 4.4 — Core Deployment Patterns for Scaling on NVIDIA Infrastructure)
An enterprise AI platform team is standardizing how it deploys and scales agentic workloads across its NVIDIA GPU infrastructure. Which two deployment patterns are MOST suitable? **(Choose two.)**

- A) Bare-metal servers with manual GPU and compute allocation
- B) Static virtual machines provisioned with fixed capacity
- C) CPU-only serverless functions without GPU acceleration
- D) Containerized serving with NVIDIA NIM (NVIDIA Inference Microservices)
- E) Kubernetes orchestration paired with Horizontal Pod Autoscaling (HPA)

<details>
<summary>Answer & Rationale</summary>

**Correct: D, E**  
**Containerized NVIDIA NIM microservices (D)** deliver portable, performance-tuned GPU inference endpoints, while **Kubernetes orchestration with HPA (E)** automatically scales replicas to track fluctuating agentic demand.

- **A (Incorrect):** Manual bare-metal provisioning lacks elasticity and creates heavy operational toil.
- **B (Incorrect):** Static VMs either sit idle during troughs or bottleneck during demand spikes.
- **C (Incorrect):** Serverless platforms without GPU acceleration cannot sustain low-latency LLM inference.
</details>

---

### Q14 (Objective 4.5 — Post-Training Quantization + NIM Portability Across Heterogeneous GPUs)
An industrial manufacturing firm is rolling out visual quality-inspection agents that analyze camera feeds and sensor telemetry across dozens of factories. The agents must maintain consistent sub-100ms inference times for high-speed assembly lines while running across heterogeneous NVIDIA GPU environments—ranging from edge RTX 6000 workstations on factory floors to centralized DGX clusters—without sacrificing detection accuracy. Which optimization and deployment approach best delivers low latency and hardware portability across these diverse GPU memory footprints?

- A) Package agents in CUDA-enabled Docker containers using sequential layer-by-layer inference with GPU-to-CPU memory transfers between layers to prevent VRAM exhaustion.
- B) Run agents inside NVIDIA NIM containers configured for CPU-optimized inference so every factory avoids GPU memory constraints and achieves uniform behavior.
- C) Compile models with NVIDIA TensorRT in full FP32 precision with no quantization or memory compression, mandating 32GB+ VRAM at every plant.
- D) Apply post-training quantization to optimize model memory and throughput, and package the agents with NVIDIA NIM for portable execution across diverse GPU architectures and VRAM sizes.

<details>
<summary>Answer & Rationale</summary>

**Correct: D**  
Combining **post-training quantization with NVIDIA NIM deployment** shrinks VRAM requirements and accelerates inference so inspection agents achieve sub-100ms latency portably across both edge RTX 6000 workstations and DGX systems.

- **A (Incorrect):** Shuttling tensors across PCIe between GPU and CPU on every layer introduces severe latency overhead, breaking the sub-100ms target.
- **B (Incorrect):** CPU-only inference cannot meet sub-100ms real-time inspection deadlines.
- **C (Incorrect):** Unquantized FP32 requiring 32GB+ VRAM excludes smaller edge workstations and prevents multi-site portability.
</details>

---

### Q15 (Objective 4.4 & 4.5 — NIM Operator + Custom-Metrics HPA for 10× Variable Multi-Agent Loads)
An insurance carrier is launching a multi-agent claims-adjudication platform composed of three specialized services: a reasoning LLM for policy interpretation, an embedding service for precedent lookup, and a reranking service for evidence prioritization. Daytime business hours generate 10× the baseline request volume, while overnight traffic drops to a trickle. The carrier requires sub-second peak latency without paying for idle peak hardware overnight. Which NVIDIA infrastructure strategy is MOST scalable and cost-effective?

- A) Run the three agents directly on standalone NVIDIA RTX workstations without containers or orchestration, distributing traffic via round-robin load balancing.
- B) Dedicate separate NVIDIA DGX nodes to each agent with static peak-capacity sizing and manual daily adjustments based on yesterday's traffic logs.
- C) Deploy NVIDIA NIM microservices on Kubernetes using the NVIDIA NIM Operator for lifecycle management and Horizontal Pod Autoscaling driven by custom inference metrics.
- D) Co-locate all three agents on a single uncontainerized large GPU server and scale vertically by swapping to bigger GPU instances when load grows.

<details>
<summary>Answer & Rationale</summary>

**Correct: C**  
**NVIDIA NIM microservices on Kubernetes + the NVIDIA NIM Operator + custom-metrics HPA** let each specialized agent tier (reasoning LLM, embedding, reranker) scale out independently for 10× daytime peaks and scale back down overnight.

- **A (Incorrect):** Unorchestrated workstations cannot autoscale, and round-robin load balancing is blind to GPU saturation and query complexity.
- **B (Incorrect):** Static peak allocation and manual scaling on dedicated DGX systems waste compute overnight and react too slowly to real-time surges.
- **D (Incorrect):** Vertical scaling on a single uncontainerized host is disruptive, slow, and lacks horizontal elasticity.
</details>

---

### Q16 (Objective 4.4 — Kubernetes vs. Slurm)
An AI infrastructure team is transitioning a fleet of always-on agentic microservices from a traditional HPC cluster managed by Slurm to Kubernetes. What key operational advantages does Kubernetes provide over Slurm for serving production agentic workloads?

- A) Kubernetes delivers elastic autoscaling, automated container restarts, dynamic scheduling, container-level fault isolation, and built-in monitoring integration.
- B) Kubernetes is universally superior to Slurm for both large-scale distributed training and online inference, replacing HPC schedulers across all workloads.
- C) Kubernetes is specifically engineered for high-throughput offline HPC batch jobs while adding failover and monitoring for large runs.
- D) Kubernetes enforces a uniform execution model that avoids workload-specific optimization across services.

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
**Kubernetes** excels at long-running production AI services (such as NIM microservices managed by the NIM Operator alongside Triton), offering **autoscaling, automatic restarts, dynamic scheduling, container fault isolation, and integrated monitoring**.

- **B (Incorrect):** Slurm remains widely preferred for tightly coupled, large-scale HPC distributed training; Kubernetes is not automatically better for both.
- **C (Incorrect):** Slurm—not Kubernetes—is purpose-built for high-throughput HPC batch scheduling; Kubernetes is designed for persistent microservices.
- **D (Incorrect):** Does not describe a real operational advantage of Kubernetes.
</details>

---

### Q17 (Objective 4.4 — Container Orchestration Autoscaling for Unpredictable Usage)
A B2B SaaS analytics vendor is preparing to release an interactive research-agent workspace whose customer demand is highly erratic—quiet during off-hours, with sudden surges during quarterly reporting windows. The platform team must avoid paying for idle GPU capacity during lulls while automatically provisioning compute during spikes. Which deployment approach best balances cost control and elasticity?

- A) Conduct scheduled manual capacity reviews to resize infrastructure based on projected customer counts.
- B) Inspect historical logs once a month and adjust cluster sizing manually after analyzing past demand.
- C) Provision fixed-size virtual machine clusters so identical compute capacity remains reserved around the clock.
- D) Configure autoscaling policies within a container orchestration platform to expand and shrink resources dynamically as workload demand shifts.

<details>
<summary>Answer & Rationale</summary>

**Correct: D**  
**Autoscaling policies in a container orchestration platform (such as Kubernetes)** automatically add capacity during sudden bursts and reclaim resources during quiet stretches, preventing both outages and continuous peak overprovisioning.

- **A & B (Incorrect):** Periodic manual reviews and monthly log reviews are far too slow to respond to unpredictable real-time traffic swings.
- **C (Incorrect):** Fixed-size VM clusters either waste budget during low demand or saturate during unexpected spikes.
</details>

---

### Q18 (Objective 4.1 & 4.2 — Production Operationalization Stack for NVIDIA Agentic Systems)
A media-intelligence enterprise needs to operationalize and scale a multi-modal agentic pipeline built on NeMo Guardrails, NVIDIA NIM microservices, TensorRT-LLM, and Triton Inference Server. Which production architecture aligns with NVIDIA best practices?

- A) Package services in Docker containers orchestrated by Kubernetes, automate releases through MLOps CI/CD pipelines, and track agent and GPU health with Prometheus and Grafana.
- B) Run every agent directly on bare-metal hosts to eliminate container overhead, relying on custom shell scripts for deployment orchestration and health checks.
- C) Consolidate all agents onto a single high-end GPU node to minimize network hops, using cron jobs for periodic health checks and updates.
- D) Deploy each agent as an independent serverless function to avoid infrastructure management, relying solely on default cloud serverless scaling and logs.

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
**Docker containers + Kubernetes orchestration + MLOps CI/CD pipelines + Prometheus/Grafana observability** form the standard production blueprint for operating NIM, TensorRT-LLM, Triton, and NeMo Guardrails at scale.

- **B (Incorrect):** Bare metal with ad-hoc scripts lacks autoscaling, rolling deployments, and automated self-healing.
- **C (Incorrect):** A single GPU host creates a single point of failure with no horizontal scaling, and cron polling reacts too slowly to live outages.
- **D (Incorrect):** Standard serverless functions generally lack dedicated GPU acceleration and persistent execution context needed for multi-modal agent pipelines.
</details>

---

### Q19 (Objective 4.1 & 4.5 — Geo-Distributed Deployments, Rolling Updates & Resource Monitoring)
A global travel-booking platform operates agentic itinerary assistants across multiple regional data centers. Engineering leadership requires low latency for travelers worldwide, uninterrupted availability during platform upgrades, and predictable infrastructure costs. Which operational practice best satisfies all three goals?

- A) Enforce recurring maintenance windows with planned agent downtime for upgrades and tuning.
- B) Run geo-distributed deployments paired with rolling updates and continuous resource utilization monitoring.
- C) Provision top-tier flagship GPUs for every agent instance across all regions regardless of task complexity.
- D) Centralize all agent workloads in a single data center with static capacity allocation and centralized monitoring.

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
**Geo-distributed deployments** place inference close to regional users to reduce latency, **rolling updates** maintain zero-downtime availability during upgrades, and **resource utilization monitoring** keeps spend predictable.

- **A (Incorrect):** Planned downtime violates the requirement for uninterrupted service.
- **C (Incorrect):** Assigning flagship GPUs indiscriminately to every agent inflates costs unnecessarily.
- **D (Incorrect):** A single centralized data center increases cross-region latency, and static allocation cannot align cost with variable demand.
</details>

---

### Q20 (Objective 4.5 — Profiling Nemotron Variants & MIG Partitioning Across A100/H100 Clusters)
A cloud engineering team is auditing GPU utilization inefficiencies across mixed NVIDIA A100 and H100 clusters hosting several Llama Nemotron model variants for an enterprise agent fleet. Which two practices best identify optimal GPU allocation strategies? **(Choose two.)**

- A) Let Nemotron variants passively observe live traffic and self-allocate cluster resources without structured profiling.
- B) Profile compute and memory utilization for each Nemotron variant and match each model to the most suitable GPU tier.
- C) Place all agent workloads onto H100 GPUs and rely on hardware profiles to adjust automatically for model size and load.
- D) Evaluate concurrent execution density by applying Multi-Instance GPU (MIG) partitioning across heterogeneous workload types.

<details>
<summary>Answer & Rationale</summary>

**Correct: B, D**  
Eliminating waste on mixed A100/H100 fleets requires **profiling each Nemotron variant's resource footprint to right-size its GPU tier (B)** and **evaluating Multi-Instance GPU (MIG) partitioning for isolated concurrent execution (D)**.

- **A (Incorrect):** Passive observation without deliberate profiling and tier-matching does not uncover optimal GPU placement or MIG partitioning opportunities.
- **C (Incorrect):** Running every agent on H100s squanders premium accelerator capacity on smaller models that run cost-effectively on A100s.
</details>

---

### Q21 (Objective 4.5 — Multi-Region Architecture, Automated Failover & Dynamic Allocation)
An international fintech payments company is scaling its dispute-resolution agentic platform to support merchants and cardholders worldwide. The system must minimize downtime and absorb sudden regional traffic spikes cleanly. Which architectural strategy best achieves global reliability and scalability?

- A) Adopt MLOps pipelines strictly to accelerate continuous model training and rapid production releases.
- B) Build a distributed architecture featuring multi-region deployment, automated failover, and dynamic resource allocation.
- C) Containerize agent services with Docker alone to standardize packaging and simplify local updates.
- D) Run hardware profiling on existing nodes solely to boost per-GPU efficiency across deployed instances.

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Global reach, minimal downtime, and spike resilience depend on a **distributed multi-region architecture with automated failover and dynamic resource allocation**.

- **A (Incorrect):** MLOps CI/CD improves release cadence, not multi-region availability or automated failover.
- **C (Incorrect):** Docker standardizes container packaging, but does not itself deliver geographic distribution, failover, or elastic scaling.
- **D (Incorrect):** Hardware profiling tunes per-node utilization rather than global fault tolerance.
</details>

---

### Q22 (Objective 4.3 & 4.5 — Per-Agent Cost Attribution & Nsight GPU Profiling for HPA)
An enterprise IT-operations platform runs a multi-agent fleet (triage, root-cause, and remediation agents) that suffers from unpredictable scaling costs and latency bottlenecks during major incident windows. Which two analysis methods most effectively uncover infrastructure efficiency and reliability improvements? **(Choose two.)**

- A) Hold compute allocation flat across all hours of the day to observe baseline traffic impact on long-term infrastructure efficiency.
- B) Scale the entire agent fleet from aggregate cluster-wide performance metrics using coarse system-level dashboards.
- C) Run agents with configurable scaling policies to observe how different adjustment rules affect stability during variable demand.
- D) Instrument distributed tracing with per-agent-type cost attribution, linking resource usage to business-value metrics to pinpoint deployment optimizations.
- E) Conduct detailed workload profiling with NVIDIA Nsight to inspect GPU utilization patterns, expose underutilized compute, and tune batch sizing for Kubernetes HPA.

<details>
<summary>Answer & Rationale</summary>

**Correct: D, E**  
**Distributed tracing with per-agent-type cost attribution (D)** reveals which specific agent roles drive spend relative to business outcomes, while **NVIDIA Nsight workload profiling (E)** uncovers GPU utilization bottlenecks and optimizes batch sizing for Kubernetes HPA.

- **A (Incorrect):** Flat 24/7 allocation wastes compute off-peak and obscures peak/off-peak imbalances.
- **B (Incorrect):** Aggregate cluster metrics mask per-agent-type cost and latency hotspots.
- **C (Incorrect):** Configurable policies allow experimentation, but do not diagnose which agent tiers or GPU parameters cause the bottlenecks.
</details>

---

### Q23 (Objective 4.4 — Container Orchestration, Load Balancing & Monitoring at Scale)
An online education platform is launching a multi-agent tutoring system expected to serve thousands of concurrent learners. The engineering team needs dependable uptime, smooth scaling under rising enrollment, and controlled operating costs. Which deployment approach is MOST effective for production scale?

- A) Omit load balancers between agent replicas to reduce architectural complexity and keep scaling straightforward.
- B) Deploy a continuous monitoring stack on its own to observe performance and manually adapt capacity as demand evolves.
- C) Host every agent on one high-spec server with continuous monitoring to keep hardware utilization high.
- D) Run agents on a container orchestration platform paired with load balancing and continuous performance monitoring.

<details>
<summary>Answer & Rationale</summary>

**Correct: D**  
**Container orchestration (Kubernetes) + load balancing + continuous performance monitoring** (e.g., NVIDIA GPU Operator, DCGM, Prometheus) enables resilient, horizontally scalable serving for thousands of simultaneous users.

- **A (Incorrect):** Skipping load balancing creates single-instance bottlenecks and causes full outages on pod failure.
- **B (Incorrect):** Monitoring alone provides visibility but cannot distribute traffic or autoscale without orchestration and load balancing.
- **C (Incorrect):** A single host introduces a single point of failure and a hard vertical capacity ceiling.
</details>

---

### Q24 (Objective 4.3 & 4.4 — NVIDIA GPU Performance Optimization Strategies)
An AI systems team is tuning a production agentic inference stack running on NVIDIA GPU clusters to raise throughput and lower end-to-end latency. Which two optimization strategies are MOST effective? **(Choose two.)**

- A) Coordinate workloads across multiple GPUs to distribute inference and increase overall system throughput.
- B) Apply TensorRT-LLM optimizations to cut inference latency through fused kernels and optimized KV-cache memory management.
- C) Add more GPU VRAM capacity on the assumption that extra memory alone automatically accelerates inference speed.
- D) Hand-tune individual kernel launch parameters in isolation while disregarding end-to-end pipeline bottlenecks.

<details>
<summary>Answer & Rationale</summary>

**Correct: A, B**  
**Multi-GPU workload coordination (A)** scales throughput across accelerators, and **TensorRT-LLM optimizations (B)** lower latency via kernel fusion, quantization, and efficient KV-cache handling.

- **C (Incorrect):** Additional VRAM lets larger models fit, but does not by itself speed up models that already fit in memory.
- **D (Incorrect):** Tuning isolated kernels without considering overall pipeline dynamics often shifts or worsens bottlenecks elsewhere.
</details>

---

### Q25 (Objective 4.4 & 4.5 — Automated Workload Management & Resource Scheduling)
A retail banking group is deploying a multi-agent financial advisory platform across a containerized multi-GPU cluster. The platform must remain highly available, scale elastically under high client volume, and control GPU spend. Which practice is MOST critical for production success?

- A) Statically pin user requests to specific agent instances to simplify coordination while expanding cluster hardware as needed.
- B) Tune GPU utilization frameworks strictly for peak performance without incorporating cost analysis into scheduling decisions.
- C) Run all agents on a single host to establish a baseline and minimize setup complexity before considering multi-node deployment.
- D) Adopt automated workload management and resource scheduling frameworks to optimize GPU utilization and maintain high availability.

<details>
<summary>Answer & Rationale</summary>

**Correct: D**  
**Automated workload management and resource scheduling frameworks** (e.g., Kubernetes with NVIDIA GPU Operator or NVIDIA Run:ai) dynamically align GPU allocation with real-time demand while maintaining fault tolerance and cost control.

- **A (Incorrect):** Static request pinning breaks down under traffic skew, GPU saturation, or node failures.
- **B (Incorrect):** Ignoring cost analysis while optimizing only for peak throughput drives up total cost of ownership.
- **C (Incorrect):** A single-host setup is a single point of failure unsuitable for production banking workloads.
</details>

---

### Q26 (Objective 4.3 — Diagnosing Degrading Response Times Under Increasing Load)
An SRE team notices that a production document-analysis agent's response times degrade steadily as concurrent user load grows. Which diagnostic methodology most effectively pinpoints the scalability bottlenecks and optimization opportunities?

- A) Monitor average response latency while reviewing high-level stage metrics and general resource trends across components.
- B) Run benchmarks at fixed low concurrency and compare them against controlled stress tests to infer production behavior.
- C) Profile each major pipeline stage using distributed tracing, inspect GPU utilization with NVIDIA performance tools, and map queuing delays across varying workload patterns.
- D) Measure model inference time alongside preprocessing, tool-calling, and output-formatting durations without examining GPU or queue behavior.

<details>
<summary>Answer & Rationale</summary>

**Correct: C**  
**Stage-level distributed tracing + NVIDIA GPU profiling (Nsight / DCGM / GenAI-Perf) + mapping queuing delays against varying concurrency** cleanly separates compute saturation, memory pressure, queue buildup, and slow external tools.

- **A (Incorrect):** Average latency masks p95/p99 tail spikes and fails to isolate the exact bottleneck stage.
- **B (Incorrect):** Fixed low-load testing cannot expose high-concurrency contention or queuing bottlenecks.
- **D (Incorrect):** Timing stages without GPU utilization telemetry and queue-delay mapping misses compute vs. scheduling bottlenecks.
</details>
