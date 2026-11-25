"""
Lab 01 (SOLUTION): Production Drift Detector, Canary Gate & TRT-LLM RCA
=======================================================================
Covers NCP-AAI Objectives 8.1, 8.2, 8.3, 8.4, 8.5.
"""

from __future__ import annotations

import math


def compute_psi(expected: list[float], actual: list[float], eps: float = 1e-6) -> tuple[float, str]:
    if len(expected) != len(actual) or not expected:
        raise ValueError("expected and actual must be non-empty lists of equal length")
    psi = 0.0
    for e, a in zip(expected, actual):
        e_c = max(e, eps)
        a_c = max(a, eps)
        psi += (a_c - e_c) * math.log(a_c / e_c)
    if psi < 0.1:
        status = "STABLE"
    elif psi <= 0.25:
        status = "MODERATE_DRIFT"
    else:
        status = "SIGNIFICANT_DRIFT"
    return round(psi, 4), status


def evaluate_canary_gate(
    baseline: dict[str, float],
    canary: dict[str, float],
) -> tuple[str, list[str]]:
    reasons: list[str] = []
    if canary["error_rate"] > baseline["error_rate"] + 0.01 + 1e-12:
        reasons.append("ERROR_RATE_SPIKE")
    if canary["p95_latency_ms"] > baseline["p95_latency_ms"] * 1.25 + 1e-12:
        reasons.append("LATENCY_REGRESSION")
    if canary["faithfulness"] < baseline["faithfulness"] - 0.03 - 1e-12:
        reasons.append("FAITHFULNESS_DROP")
    reasons.sort()
    return ("ROLLBACK", reasons) if reasons else ("PROMOTE", [])


def diagnose_trtllm_log(log_line: str) -> str:
    low = log_line.lower()
    if "kv cache" in low or "cuda out of memory" in low:
        return "KV_CACHE_OOM"
    if "engine file is incompatible" in low or "version mismatch" in low:
        return "ENGINE_VERSION_MISMATCH"
    if "nccl" in low or "/dev/shm" in low or "cuda graph warmup" in low:
        return "NCCL_HANG"
    if "xid" in low:
        return "GPU_XID_HARDWARE_FAULT"
    return "UNKNOWN"
