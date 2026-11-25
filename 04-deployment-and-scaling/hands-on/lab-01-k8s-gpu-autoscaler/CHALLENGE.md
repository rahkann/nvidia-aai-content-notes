# Challenge 01: K8s NIM Production Auditor, HPA Calculator & GPU Fleet Planner

**Objectives Tested:** `4.2` (Immutable Pinning), `4.3` (Throughput/FP8), `4.4` (K8s Probes & Custom-Metrics HPA), `4.5` (HA & Cost Optimization)

---

## Your Mission

Complete the **3 production DevOps/AgentOps TODOs** in `starter/capacity_planner.py`:

1. **`audit_k8s_nim_config(cfg)` (`Obj 4.2`, `4.4`, `4.5`)**:
   - Inspect a simplified Kubernetes NIM deployment dict and return a list of violation codes:
     - `"UNPINNED_IMAGE"` if `cfg["image"]` ends with `":latest"` or has no `":"` tag
     - `"MISSING_STARTUP_PROBE"` if not `cfg.get("has_startup_probe")`
     - `"MISSING_READINESS_PROBE"` if not `cfg.get("has_readiness_probe")`
     - `"CPU_HPA_ANTI_PATTERN"` if `cfg.get("hpa_metric") == "cpu"`
     - `"NO_HA_BASELINE"` if `cfg.get("min_replicas", 0) < 2`
2. **`compute_hpa_desired_replicas(...)` (`Obj 4.4`)**:
   - Implement the Kubernetes HPA formula: `desired = math.ceil(current_replicas * (current_queue_us / target_queue_us))`, clamped to `[min_replicas, max_replicas]`.
3. **`plan_gpu_fleet_cost(rps_peak, route_to_70b_share, fp8_enabled)` (`Obj 4.3`, `4.5`)**:
   - Compute required **8B MIG replicas** and **70B GPU replicas** (with HA minimum `2` each when traffic > 0) and total hourly cost (`$/hr`), demonstrating how **FP8 quantization** (halves GPUs per 70B replica & boosts throughput 1.6×) + **Dynamic Routing** slash TCO!

---

## How to Test

```bash
LAB_TARGET=starter python3 -m unittest discover -s 04-deployment-and-scaling/hands-on/lab-01-k8s-gpu-autoscaler/tests -v
LAB_TARGET=solution python3 -m unittest discover -s 04-deployment-and-scaling/hands-on/lab-01-k8s-gpu-autoscaler/tests -v
```
