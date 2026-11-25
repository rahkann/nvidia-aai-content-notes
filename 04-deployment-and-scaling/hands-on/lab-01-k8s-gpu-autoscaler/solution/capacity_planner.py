"""
Lab 01 (SOLUTION): K8s NIM Production Auditor, HPA Calculator & GPU Fleet Planner
=================================================================================
Covers NCP-AAI Objectives 4.2, 4.3, 4.4, 4.5.
"""

from __future__ import annotations

import math
from typing import Any


def audit_k8s_nim_config(cfg: dict[str, Any]) -> list[str]:
    violations: list[str] = []
    image = cfg.get("image", "")
    if ":" not in image or image.endswith(":latest"):
        violations.append("UNPINNED_IMAGE")
    if not cfg.get("has_startup_probe"):
        violations.append("MISSING_STARTUP_PROBE")
    if not cfg.get("has_readiness_probe"):
        violations.append("MISSING_READINESS_PROBE")
    if cfg.get("hpa_metric") == "cpu":
        violations.append("CPU_HPA_ANTI_PATTERN")
    if cfg.get("min_replicas", 0) < 2:
        violations.append("NO_HA_BASELINE")
    return sorted(violations)


def compute_hpa_desired_replicas(
    current_replicas: int,
    current_queue_us: float,
    target_queue_us: float,
    min_replicas: int = 2,
    max_replicas: int = 10,
) -> int:
    if target_queue_us <= 0 or min_replicas < 1:
        raise ValueError("target_queue_us must be > 0 and min_replicas >= 1")
    desired = math.ceil(current_replicas * (current_queue_us / target_queue_us))
    return max(min_replicas, min(max_replicas, desired))


def plan_gpu_fleet_cost(
    rps_peak: float,
    route_to_70b_share: float,
    fp8_enabled: bool,
    gpu_hourly_cost: float = 3.50,
) -> dict[str, Any]:
    rps_70b = rps_peak * route_to_70b_share
    rps_8b = rps_peak - rps_70b

    gpus_per_70b = 2 if fp8_enabled else 4
    rps_per_70b_replica = 16.0 if fp8_enabled else 10.0

    rps_per_8b_replica = 40.0
    gpus_per_8b = 0.25

    replicas_70b = max(2, math.ceil(rps_70b / rps_per_70b_replica)) if rps_70b > 0 else 0
    replicas_8b = max(2, math.ceil(rps_8b / rps_per_8b_replica)) if rps_8b > 0 else 0

    total_gpus = replicas_70b * gpus_per_70b + math.ceil(replicas_8b * gpus_per_8b)
    hourly_cost_usd = round(total_gpus * gpu_hourly_cost, 2)
    return {
        "replicas_70b": replicas_70b,
        "replicas_8b": replicas_8b,
        "total_gpus": total_gpus,
        "hourly_cost_usd": hourly_cost_usd,
    }
