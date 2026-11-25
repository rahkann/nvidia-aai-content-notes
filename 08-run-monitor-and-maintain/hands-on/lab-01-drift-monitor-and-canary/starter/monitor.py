"""
Lab 01 (STARTER): Production Drift Detector, Canary Gate & TRT-LLM RCA
======================================================================
Covers NCP-AAI Objectives 8.1, 8.2, 8.3, 8.4, 8.5.
Complete the 3 TODO functions below, then verify with:
  LAB_TARGET=starter python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import math


def compute_psi(expected: list[float], actual: list[float], eps: float = 1e-6) -> tuple[float, str]:
    """
    TODO (Objectives 8.1, 8.4):
    Compute Population Stability Index:
      PSI = sum((a - e) * math.log(a / e))  (with e = max(e, eps), a = max(a, eps))
    Classify:
      - psi < 0.1   -> "STABLE"
      - psi <= 0.25 -> "MODERATE_DRIFT"
      - psi > 0.25  -> "SIGNIFICANT_DRIFT"
    Return `(round(psi, 4), status)`. Raise `ValueError` if lengths differ.
    """
    raise NotImplementedError("Implement compute_psi")


def evaluate_canary_gate(
    baseline: dict[str, float],
    canary: dict[str, float],
) -> tuple[str, list[str]]:
    """
    TODO (Objectives 8.3, 8.5):
    Check 3 rollback triggers:
      - "ERROR_RATE_SPIKE" if canary["error_rate"] > baseline["error_rate"] + 0.01
      - "LATENCY_REGRESSION" if canary["p95_latency_ms"] > baseline["p95_latency_ms"] * 1.25
      - "FAITHFULNESS_DROP" if canary["faithfulness"] < baseline["faithfulness"] - 0.03
    Return `("ROLLBACK", sorted(reasons))` if any triggered, else `("PROMOTE", [])`.
    """
    raise NotImplementedError("Implement evaluate_canary_gate")


def diagnose_trtllm_log(log_line: str) -> str:
    """
    TODO (Objective 8.2):
    Match case-insensitive production log patterns:
      - "kv cache" or "cuda out of memory" -> "KV_CACHE_OOM"
      - "engine file is incompatible" or "version mismatch" -> "ENGINE_VERSION_MISMATCH"
      - "nccl" or "/dev/shm" or "cuda graph warmup" -> "NCCL_HANG"
      - "xid" -> "GPU_XID_HARDWARE_FAULT"
      - otherwise -> "UNKNOWN"
    """
    raise NotImplementedError("Implement diagnose_trtllm_log")
