"""
Lab 02 (SOLUTION): NVIDIA Data Flywheel & Routing Parameter Optimizer
=====================================================================
Covers NCP-AAI Objectives 3.3, 3.4, 3.5.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


@dataclass
class FeedbackItem:
    trace_id: str
    prompt: str
    agent_output: str
    rating: int
    category_tag: str
    reviewer_role: str
    expected_output: str = ""


@dataclass
class QueryProfile:
    query_id: str
    complexity: float
    acc_8b: float
    acc_70b: float
    lat_8b_ms: float = 400.0
    lat_70b_ms: float = 2400.0
    cost_8b: float = 0.0005
    cost_70b: float = 0.0050


def scrub_pii(text: str) -> str:
    text = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    text = SSN_RE.sub("[REDACTED_SSN]", text)
    return text


class FeedbackFlywheel:
    def __init__(self, items: list[FeedbackItem]) -> None:
        self.items = items

    def build_dpo_pairs(self) -> list[dict[str, str]]:
        pairs: list[dict[str, str]] = []
        for item in self.items:
            if item.rating < 0 and item.reviewer_role == "domain_sme" and item.expected_output.strip():
                pairs.append(
                    {
                        "trace_id": item.trace_id,
                        "prompt": scrub_pii(item.prompt),
                        "chosen": scrub_pii(item.expected_output),
                        "rejected": scrub_pii(item.agent_output),
                    }
                )
        return pairs

    def cluster_failures(self) -> list[tuple[str, int]]:
        counts = Counter(item.category_tag for item in self.items if item.rating < 0)
        return counts.most_common()


def optimize_routing_threshold(
    queries: list[QueryProfile],
    thresholds: list[float],
    max_avg_latency_ms: float,
    max_avg_cost: float,
) -> dict[str, float] | None:
    if not queries:
        return None
    best: dict[str, float] | None = None
    n = len(queries)
    for t in thresholds:
        acc_sum = 0.0
        lat_sum = 0.0
        cost_sum = 0.0
        for q in queries:
            use_70b = q.complexity >= t
            acc_sum += q.acc_70b if use_70b else q.acc_8b
            lat_sum += q.lat_70b_ms if use_70b else q.lat_8b_ms
            cost_sum += q.cost_70b if use_70b else q.cost_8b
        avg_acc = acc_sum / n
        avg_lat = lat_sum / n
        avg_cost = cost_sum / n
        if avg_lat <= max_avg_latency_ms and avg_cost <= max_avg_cost:
            cand = {
                "threshold": t,
                "accuracy": round(avg_acc, 4),
                "avg_latency_ms": round(avg_lat, 2),
                "avg_cost": round(avg_cost, 6),
            }
            if best is None or (cand["accuracy"], -cand["avg_cost"]) > (best["accuracy"], -best["avg_cost"]):
                best = cand
    return best
