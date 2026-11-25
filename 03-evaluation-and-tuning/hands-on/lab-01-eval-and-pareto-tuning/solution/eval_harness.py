"""
Lab 01 (SOLUTION): Decoupled Eval Harness, Pareto Selector & Root-Cause Diagnoser
=================================================================================
Covers NCP-AAI Objectives 3.1, 3.2, 3.5.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class AgentCandidate:
    name: str
    accuracy: float
    p95_latency_ms: float
    cost_per_1k: float


def recall_at_k(retrieved_ids: list[str], relevant_ids: set[str], k: int) -> float:
    if not relevant_ids:
        return 1.0
    hits = len(set(retrieved_ids[:k]) & relevant_ids)
    return hits / len(relevant_ids)


def mrr(ranked_lists: list[list[str]], relevant_sets: list[set[str]]) -> float:
    if not ranked_lists:
        return 0.0
    total = 0.0
    for retrieved, rel_set in zip(ranked_lists, relevant_sets):
        rr = 0.0
        for idx, doc_id in enumerate(retrieved, start=1):
            if doc_id in rel_set:
                rr = 1.0 / idx
                break
        total += rr
    return total / len(ranked_lists)


def _dcg(rels: list[int], k: int) -> float:
    return sum((2**rel - 1) / math.log2(i + 1) for i, rel in enumerate(rels[:k], start=1))


def ndcg_at_k(retrieved_ids: list[str], relevance_grades: dict[str, int], k: int) -> float:
    rels = [relevance_grades.get(doc_id, 0) for doc_id in retrieved_ids[:k]]
    ideal_rels = sorted(relevance_grades.values(), reverse=True)
    idcg = _dcg(ideal_rels, k)
    if idcg == 0.0:
        return 0.0
    return _dcg(rels, k) / idcg


def check_stratified_regression_gate(
    baseline_slices: dict[str, float],
    candidate_slices: dict[str, float],
    max_drop: float = 0.03,
) -> tuple[bool, list[str]]:
    regressions = [
        cat
        for cat, base_val in baseline_slices.items()
        if (base_val - candidate_slices.get(cat, 0.0)) > max_drop + 1e-12
    ]
    regressions.sort()
    return (len(regressions) == 0, regressions)


def select_pareto_optimal(
    candidates: list[AgentCandidate],
    max_latency_ms: float,
    max_cost_per_1k: float,
) -> list[AgentCandidate]:
    compliant = [
        c for c in candidates if c.p95_latency_ms <= max_latency_ms and c.cost_per_1k <= max_cost_per_1k
    ]
    pareto: list[AgentCandidate] = []
    for c in compliant:
        dominated = False
        for o in compliant:
            if o is c:
                continue
            better_or_eq = (
                o.accuracy >= c.accuracy
                and o.p95_latency_ms <= c.p95_latency_ms
                and o.cost_per_1k <= c.cost_per_1k
            )
            strictly_better = (
                o.accuracy > c.accuracy
                or o.p95_latency_ms < c.p95_latency_ms
                or o.cost_per_1k < c.cost_per_1k
            )
            if better_or_eq and strictly_better:
                dominated = True
                break
        if not dominated:
            pareto.append(c)
    pareto.sort(key=lambda x: x.accuracy, reverse=True)
    return pareto


def diagnose_bottleneck(metrics: dict[str, float]) -> str:
    if metrics["recall_at_5"] < 0.80:
        return "RETRIEVAL_RECALL"
    if metrics["mrr"] < 0.70:
        return "RETRIEVAL_RANKING"
    if metrics["faithfulness"] < 0.85:
        return "GENERATION_FAITHFULNESS"
    if metrics["step_efficiency"] < 0.70:
        return "TOOL_EFFICIENCY"
    if metrics["tool_latency_share"] > 0.65:
        return "TOOL_LATENCY"
    return "HEALTHY"
