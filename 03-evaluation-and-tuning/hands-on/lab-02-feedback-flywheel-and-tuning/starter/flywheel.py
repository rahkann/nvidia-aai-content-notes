"""
Lab 02 (STARTER): NVIDIA Data Flywheel & Routing Parameter Optimizer
====================================================================
Covers NCP-AAI Objectives 3.3, 3.4, 3.5.
Complete the TODO blocks below, then verify with:
  LAB_TARGET=starter python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass


@dataclass
class FeedbackItem:
    trace_id: str
    prompt: str
    agent_output: str
    rating: int  # +1 or -1
    category_tag: str
    reviewer_role: str  # "end_user" | "domain_sme"
    expected_output: str = ""


@dataclass
class QueryProfile:
    query_id: str
    complexity: float  # 0.0 (simple) .. 1.0 (complex)
    acc_8b: float
    acc_70b: float
    lat_8b_ms: float = 400.0
    lat_70b_ms: float = 2400.0
    cost_8b: float = 0.0005
    cost_70b: float = 0.0050


def scrub_pii(text: str) -> str:
    """
    TODO (Objective 3.3):
    Redact email addresses -> `[REDACTED_EMAIL]` and SSNs (`DDD-DD-DDDD`) -> `[REDACTED_SSN]`.
    """
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[REDACTED_EMAIL]', text)
    text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[REDACTED_SSN]', text)
    return text


class FeedbackFlywheel:
    def __init__(self, items: list[FeedbackItem]) -> None:
        self.items = items

    def build_dpo_pairs(self) -> list[dict[str, str]]:
        """
        TODO (Objective 3.3):
        Filter `self.items` to ONLY items where:
          - `rating < 0`
          - `reviewer_role == "domain_sme"` (prevents unvetted feedback poisoning)
          - `expected_output.strip()` is non-empty
        Return list of dicts with PII scrubbed:
          `{"trace_id": ..., "prompt": scrub_pii(...), "chosen": scrub_pii(expected_output), "rejected": scrub_pii(agent_output)}`.
        """
        dpo_pairs = []
        for item in self.items:
            if item.rating < 0 and item.reviewer_role == "domain_sme" and item.expected_output.strip():
                dpo_pairs.append({
                    "trace_id": item.trace_id,
                    "prompt": scrub_pii(item.prompt),
                    "chosen": scrub_pii(item.expected_output),
                    "rejected": scrub_pii(item.agent_output),
                })
        return dpo_pairs

    def cluster_failures(self) -> list[tuple[str, int]]:
        """
        TODO (Objective 3.5):
        Count `category_tag` across all items with `rating < 0` and return
        `Counter.most_common()` (descending frequency).
        """
        return Counter(
            item.category_tag for item in self.items if item.rating < 0
        ).most_common()


def optimize_routing_threshold(
    queries: list[QueryProfile],
    thresholds: list[float],
    max_avg_latency_ms: float,
    max_avg_cost: float,
) -> dict[str, float] | None:
    """
    TODO (Objective 3.4):
    For each candidate threshold `t` in `thresholds`:
    - Route query `q` to 70B if `q.complexity >= t`, else 8B.
    - Compute average `accuracy`, `avg_latency_ms`, and `avg_cost` across `queries`.
    - Keep only thresholds satisfying `avg_latency_ms <= max_avg_latency_ms` and `avg_cost <= max_avg_cost`.
    Return the best compliant dict `{"threshold": t, "accuracy": ..., "avg_latency_ms": ..., "avg_cost": ...}`
    maximizing `accuracy` (tie-break by lowest `avg_cost`), or `None` if no threshold meets SLAs.
    """
    best = None
    for t in thresholds:
        total_accuracy = 0.0
        total_latency = 0.0
        total_cost = 0.0
        for q in queries:
            if q.complexity >= t:
                total_accuracy += q.accuracy_70b
                total_latency += q.lat_70b_ms
                total_cost += q.cost_70b
            else:
                total_accuracy += q.accuracy_8b
                total_latency += q.lat_8b_ms
                total_cost += q.cost_8b
        n = len(queries)
        avg_accuracy = total_accuracy / n
        avg_latency = total_latency / n
        avg_cost = total_cost / n
        if avg_latency <= max_avg_latency_ms and avg_cost <= max_avg_cost:
            candidate = {
                "threshold": t,
                "accuracy": avg_accuracy,
                "avg_latency_ms": avg_latency,
                "avg_cost": avg_cost,
            }
            if best is None or candidate["accuracy"] > best["accuracy"] or (candidate["accuracy"] == best["accuracy"] and candidate["avg_cost"] < best["avg_cost"]):
                best = candidate
    return best
