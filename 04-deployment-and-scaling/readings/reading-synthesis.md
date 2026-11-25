# Domain 04 — Suggested Readings Synthesis

Source-by-source distilled takeaways from all 8 Suggested Readings in **Domain 04: Deployment and Scaling (5% Exam Weight)**, mapped to objectives `4.1`–`4.5`.

---

## Reading 1: Scaling LLMs With NVIDIA Triton and TensorRT-LLM Using Kubernetes
- **Source:** [NVIDIA Technical Blog](https://developer.nvidia.com/blog/scaling-llms-with-nvidia-triton-and-nvidia-tensorrt-llm-using-kubernetes/)
- **Maps to Objectives:** `4.1`, `4.3`, `4.4`, `4.5`

### Key Architectural Takeaways
1. **Why Default K8s HPA Fails for GPUs**: Standard CPU/memory HPA stays flat under heavy GPU inference loads. Instead, wire Kubernetes **HPA** to **custom Prometheus metrics** scraped from **Triton** (e.g., `nv_inference_queue_duration_us`, active request queue length) and **DCGM Exporter**.
2. **Pre-Built TensorRT-LLM Engines on Shared Volumes**: Compile TRT-LLM engines once and mount via shared Persistent Volumes / host paths so newly scaled-out pods map pre-built engines instantly instead of spending minutes recompiling on startup.
3. **Full Stack**: `TensorRT-LLM Engine → Triton Inference Server → NVIDIA Device Plugin + NFD/GFD → DCGM Exporter + Prometheus → Custom Metrics API → HPA`.

---

## Reading 2: Kube-Prometheus for GPU Telemetry (NVIDIA Docs)
- **Source:** [NVIDIA GPU Telemetry Docs](https://docs.nvidia.com/datacenter/cloud-native/gpu-telemetry/latest/kube-prometheus.html)
- **Maps to Objectives:** `4.2`, `4.3`, `4.4`

### Key Architectural Takeaways
- **NVIDIA GPU Operator**: Automates deploying NVIDIA drivers, Container Toolkit, Kubernetes Device Plugin, and the **DCGM Exporter DaemonSet** across all GPU nodes via `ClusterPolicy`.
- **DCGM Exporter**: Exposes hardware GPU telemetry (SM utilization, framebuffer memory, temperature, power draw, XID errors) in Prometheus format on `:9400/metrics`.
- **Kube-Prometheus Stack**: Uses `ServiceMonitor` CRDs to auto-discover DCGM Exporter pods, scrape metrics into Prometheus, and visualize per-pod GPU utilization in official **Grafana DCGM Dashboards**.

---

## Reading 3: Measure and Improve AI Workload Performance With NVIDIA DGX Cloud Benchmarking
- **Source:** [NVIDIA Technical Blog](https://developer.nvidia.com/blog/measure-and-improve-ai-workload-performance-with-nvidia-dgx-cloud-benchmarking/)
- **Maps to Objectives:** `4.3`, `4.5`

### Key Architectural Takeaways
- **Three Core LLM Serving KPIs**:
  1. **TTFT (Time to First Token)**: Responsiveness (driven by prompt prefill length, KV-cache reuse, tensor parallelism).
  2. **ITL (Inter-Token Latency)**: Smooth streaming speed per user (driven by memory bandwidth during decode).
  3. **Aggregate Throughput (TPS / RPS)**: User density per GPU and Total Cost of Ownership (TCO) under explicit TTFT/ITL SLAs.
- **NVIDIA GenAI-Perf**: Client-side LLM benchmarking tool that sweeps concurrency levels to plot latency-vs-throughput Pareto curves across precisions (**BF16, FP8, FP4**).
- **Disaggregated Serving**: Separates compute-bound **prefill** workers from memory-bandwidth-bound **decode** workers over NVLink/high-speed fabrics to hold strict TTFT and ITL SLAs simultaneously.

---

## Readings 4 & 5: NVIDIA TensorRT-LLM Performance Analysis & NVIDIA Nsight Systems
- **Sources:**
  - [TensorRT-LLM GitHub](https://github.com/NVIDIA/TensorRT-LLM) · [Perf Analysis Docs](https://nvidia.github.io/TensorRT-LLM/performance/perf-analysis.html)
  - [NVIDIA Nsight Systems](https://developer.nvidia.com/nsight-systems)
- **Maps to Objectives:** `4.3`, `4.5`

### Key Architectural Takeaways
1. **In-Flight Batching (Continuous Batching)**: Dynamically adds/evicts requests at the token iteration boundary, maximizing GPU utilization without static-batch padding waste.
2. **Paged KV Cache**: Allocates KV cache in fixed-size logical blocks (virtual-memory style), eliminating fragmentation, raising max concurrency, and enabling **prefix KV-cache reuse**.
3. **FP8 Quantization**: Halves memory-bandwidth pressure during **memory-bound decode** and accelerates Tensor Core GEMMs during **compute-bound prefill** on Hopper/Ada/Blackwell GPUs.
4. **Nsight Systems (`nsys profile`)**: Correlates CPU scheduling threads with GPU CUDA kernels on one timeline—exposing CPU scheduling bubbles, DRAM bandwidth saturation during decode, or KV-cache OOM fragmentation.

---

## Reading 6: Kubernetes Glossary (NVIDIA) & Agentic AI in the Factory
- **Sources:**
  - [NVIDIA Kubernetes Glossary](https://www.nvidia.com/en-us/glossary/kubernetes/)
  - [Agentic AI in the Factory Whitepaper](https://docs.nvidia.com/ai-enterprise/planning-resource/ai-factory-white-paper/latest/agentic-ai-in-the-factory.html)
- **Maps to Objectives:** `4.1`, `4.4`, `4.5`

### Key Architectural Takeaways
- **MIG (Multi-Instance GPU)**: Hardware-level spatial partitioning (A100/H100/B200) dividing 1 physical GPU into up to **7 strictly isolated GPU instances** with dedicated VRAM, L2 cache, and fault isolation.
- **GPU Time-Slicing**: Software-level temporal multiplexing allowing multiple pods to share 1 GPU (or 1 MIG slice). **No memory or fault isolation**—an OOM in one pod can impact co-located pods!
- **NVIDIA Run:ai + GPU Operator + Spectrum-X**: Orchestrates multi-tenant GPU fractional sharing, dynamic scheduling, and east-west multi-agent traffic at AI Factory scale.
