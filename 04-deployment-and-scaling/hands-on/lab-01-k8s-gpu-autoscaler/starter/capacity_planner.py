"""
Lab 01 (STARTER): K8s NIM Production Auditor, HPA Calculator & GPU Fleet Planner
================================================================================
Covers NCP-AAI Objectives 4.2, 4.3, 4.4, 4.5.
Complete the 3 TODO blocks below, then verify with:
  LAB_TARGET=starter python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import math
from typing import Any


def audit_k8s_nim_config(cfg: dict[str, Any]) -> list[str]:
    """
    TODO (Objectives 4.2, 4.4, 4.5):
    Return a sorted list of violation strings found in `cfg`:
    - `"UNPINNED_IMAGE"` if `":" not in cfg.get("image", "")` or `cfg["image"].endswith(":latest")`
    - `"MISSING_STARTUP_PROBE"` if not `cfg.get("has_startup_probe")`
    - `"MISSING_READINESS_PROBE"` if not `cfg.get("has_readiness_probe")`
    - `"CPU_HPA_ANTI_PATTERN"` if `cfg.get("hpa_metric") == "cpu"`
    - `"NO_HA_BASELINE"` if `cfg.get("min_replicas", 0) < 2`
    """
    raise NotImplementedError("Implement audit_k8s_nim_config")


def compute_hpa_desired_replicas(
    current_replicas: int,
    current_queue_us: float,
    target_queue_us: float,
    min_replicas: int = 2,
    max_replicas: int = 10,
) -> int:
    """
    TODO (Objective 4.4):
    Implement the Kubernetes HPA scaling formula:
      desired = math.ceil(current_replicas * (current_queue_us / target_queue_us))
    Clamp the result to `[min_replicas, max_replicas]`.
    Raise `ValueError` if `target_queue_us <= 0` or `min_replicas < 1`.
    """
    raise NotImplementedError("Implement compute_hpa_desired_replicas")


def plan_gpu_fleet_cost(
    rps_peak: float,
    route_to_70b_share: float,
    fp8_enabled: bool,
    gpu_hourly_cost: float = 3.50,
) -> dict[str, Any]:
    """
    TODO (Objectives 4.3, 4.5):
    Capacity & TCO model:
    - Split peak RPS: `rps_70b = rps_peak * route_to_70b_share`, `rps_8b = rps_peak - rps_70b`.
    - 70B NIM capacity per replica:
      * FP8 enabled  -> `gpus_per_70b = 2`, `rps_per_70b_replica = 16.0`
      * FP16 (False) -> `gpus_per_70b = 4`, `rps_per_70b_replica = 10.0`
    - 8B NIM on MIG (`1g.10gb` = 0.25 GPU equivalent per replica): `rps_per_8b_replica = 40.0`, `gpus_per_8b = 0.25`.
    - Required replicas (enforce HA minimum of 2 replicas whenever that tier has RPS > 0, else 0):
      * `replicas_70b = max(2, math.ceil(rps_70b / rps_per_70b_replica)) if rps_70b > 0 else 0`
      * `replicas_8b  = max(2, math.ceil(rps_8b / rps_per_8b_replica)) if rps_8b > 0 else 0`
    - Total GPUs (rounded up to whole physical GPUs):
      * `total_gpus = replicas_70b * gpus_per_70b + math.ceil(replicas_8b * gpus_per_8b)`
    - `hourly_cost_usd = round(total_gpus * gpu_hourly_cost, 2)`
    Return `{"replicas_70b": ..., "replicas_8b": ..., "total_gpus": ..., "hourly_cost_usd": ...}`.
    """
    raise NotImplementedError("Implement plan_gpu_fleet_cost")
