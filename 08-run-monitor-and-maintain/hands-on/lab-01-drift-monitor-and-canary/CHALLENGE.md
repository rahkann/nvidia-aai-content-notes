# Challenge 01: Production Drift Detector, Canary Rollback Gate & TRT-LLM RCA

**Objectives Tested:** `8.1` (PSI Drift & SLOs), `8.2` (TRT-LLM / DCGM RCA), `8.3`–`8.5` (Canary Rollback & Uptime)

---

## Your Mission

Complete the **3 production SRE/MLOps TODOs** in `starter/monitor.py`:

1. **`compute_psi(expected, actual)` (`Obj 8.1`, `8.4`)**:
   - Compute $\text{PSI} = \sum (a_i - e_i) \cdot \ln(a_i / e_i)$ (clamping zeros to `1e-6` to avoid `log(0)`).
   - Return `(round(psi, 4), status)` where `status` is `"STABLE"` (`< 0.1`), `"MODERATE_DRIFT"` (`0.1 <= psi <= 0.25`), or `"SIGNIFICANT_DRIFT"` (`> 0.25`).
2. **`evaluate_canary_gate(baseline, canary)` (`Obj 8.3`, `8.5`)**:
   - Compare canary vs. baseline operational & functional metrics. Trigger `"ROLLBACK"` (with list of violated checks) if:
     - `canary["error_rate"] > baseline["error_rate"] + 0.01`
     - `canary["p95_latency_ms"] > baseline["p95_latency_ms"] * 1.25`
     - `canary["faithfulness"] < baseline["faithfulness"] - 0.03`
   - Otherwise return `("PROMOTE", [])`.
3. **`diagnose_trtllm_log(log_line)` (`Obj 8.2`)**:
   - Classify production TensorRT-LLM / DCGM failure signatures into `"KV_CACHE_OOM"`, `"ENGINE_VERSION_MISMATCH"`, `"NCCL_HANG"`, `"GPU_XID_HARDWARE_FAULT"`, or `"UNKNOWN"`.

---

## How to Test

```bash
LAB_TARGET=starter python3 -m unittest discover -s 08-run-monitor-and-maintain/hands-on/lab-01-drift-monitor-and-canary/tests -v
LAB_TARGET=solution python3 -m unittest discover -s 08-run-monitor-and-maintain/hands-on/lab-01-drift-monitor-and-canary/tests -v
```
