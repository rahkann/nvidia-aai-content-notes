"""
Lab 01 (STARTER): Decoupled Eval Harness, Pareto Selector & Root-Cause Diagnoser
================================================================================
Covers NCP-AAI Objectives 3.1, 3.2, 3.5.
Complete the TODO blocks below, then verify with:
  LAB_TARGET=starter python3 -m unittest discover -s tests -v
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
    """
    TODO (Objective 3.1):
    Compute Recall@K = |retrieved[:k] ∩ relevant_ids| / |relevant_ids|.
    Return 1.0 if `relevant_ids` is empty.
    """
    if not relevant_ids:
        return 1.0
    retrieved_at_k = retrieved_ids[:k]
    hits = sum(1 for doc_id in retrieved_at_k if doc_id in relevant_ids)
    return hits / len(relevant_ids)


def mrr(ranked_lists: list[list[str]], relevant_sets: list[set[str]]) -> float:
    """
    TODO (Objective 3.1):
    Compute Mean Reciprocal Rank across all queries:
    For each (retrieved, rel_set), find the 1-indexed rank of the FIRST doc in `rel_set`
    (reciprocal rank = 1 / rank, or 0.0 if none found). Return the mean across queries.
    """
    reciprocal_ranks = []
    for retrieved, rel_set in zip(ranked_lists, relevant_sets):
        rank = 0
        for i, doc_id in enumerate(retrieved, start=1):
            if doc_id in rel_set:
                rank = i
                break
        reciprocal_ranks.append(1 / rank if rank > 0 else 0.0)
    return sum(reciprocal_ranks) / len(reciprocal_ranks) if reciprocal_ranks else 0.0


def ndcg_at_k(retrieved_ids: list[str], relevance_grades: dict[str, int], k: int) -> float:
    """
    TODO (Objective 3.1):
    Compute NDCG@K using graded relevance:
      DCG@K = sum((2**rel - 1) / log2(i + 1) for i in 1..K)
      IDCG@K = DCG@K of the ideal ordering (all grades sorted descending, top k)
    Return 0.0 if IDCG@K == 0.
    """
    retrieved_at_k = retrieved_ids[:k]
    dcg = 0.0
    for i, doc_id in enumerate(retrieved_at_k, start=1):
        rel = relevance_grades.get(doc_id, 0)
        dcg += (2**rel - 1) / math.log2(i + 1)
    ideal_rels = sorted(relevance_grades.values(), reverse=True)[:k]
    idcg = sum((2**rel - 1) / math.log2(i + 1) for i, rel in enumerate(ideal_rels, start=1))
    return dcg / idcg if idcg > 0 else 0.0


def check_stratified_regression_gate(
    baseline_slices: dict[str, float],
    candidate_slices: dict[str, float],
    max_drop: float = 0.03,
) -> tuple[bool, list[str]]:
    """
    TODO (Objective 3.2):
    Compare `candidate_slices[cat]` vs `baseline_slices[cat]` for every category in `baseline_slices`.
    If `baseline_slices[cat] - candidate_slices.get(cat, 0.0) > max_drop`, record `cat` in `regressions`.
    Return `(len(regressions) == 0, sorted(regressions))`.
    """
    regressions = []
    for cat, baseline_value in baseline_slices.items():
        candidate_value = candidate_slices.get(cat, 0.0)
        if baseline_value - candidate_value > max_drop:
            regressions.append(cat)
    return (len(regressions) == 0, sorted(regressions))


def select_pareto_optimal(
    candidates: list[AgentCandidate],
    max_latency_ms: float,
    max_cost_per_1k: float,
) -> list[AgentCandidate]:
    """
    TODO (Objective 3.2):
    1. Filter to SLA-compliant candidates (`p95_latency_ms <= max_latency_ms` and `cost_per_1k <= max_cost_per_1k`).
    2. Remove any candidate `c` that is strictly dominated by another compliant candidate `o`
       (i.e., `o.accuracy >= c.accuracy`, `o.p95_latency_ms <= c.p95_latency_ms`, `o.cost_per_1k <= c.cost_per_1k`,
       with at least one strict inequality).
    3. Return Pareto-optimal candidates sorted by `accuracy` descending.
    """
    sla_compliant = [
        c for c in candidates if c.p95_latency_ms <= max_latency_ms and c.cost_per_1k <= max_cost_per_1k
    ]
    pareto_optimal = []
    for c in sla_compliant:
        dominated = False
        for o in sla_compliant:
            if o is c:
                continue
            if (
                o.accuracy >= c.accuracy and
                o.p95_latency_ms <= c.p95_latency_ms and
                o.cost_per_1k <= c.cost_per_1k and
                (o.accuracy > c.accuracy or o.p95_latency_ms < c.p95_latency_ms or o.cost_per_1k < c.cost_per_1k)
            ):
                dominated = True
                break
        if not dominated:
            pareto_optimal.append(c)
    return sorted(pareto_optimal, key=lambda x: x.accuracy, reverse=True)


def diagnose_bottleneck(metrics: dict[str, float]) -> str:
    """
    TODO (Objective 3.5):
    Apply decoupled diagnostic priority order:
    1. If `metrics["recall_at_5"] < 0.80` -> return `"RETRIEVAL_RECALL"`
    2. Else if `metrics["mrr"] < 0.70` -> return `"RETRIEVAL_RANKING"`
    3. Else if `metrics["faithfulness"] < 0.85` -> return `"GENERATION_FAITHFULNESS"`
    4. Else if `metrics["step_efficiency"] < 0.70` -> return `"TOOL_EFFICIENCY"`
    5. Else if `metrics["tool_latency_share"] > 0.65` -> return `"TOOL_LATENCY"`
    6. Else -> return `"HEALTHY"`
    """
    if metrics["recall_at_5"] < 0.80:
        return "RETRIEVAL_RECALL"
    elif metrics["mrr"] < 0.70:
        return "RETRIEVAL_RANKING"
    elif metrics["faithfulness"] < 0.85:
        return "GENERATION_FAITHFULNESS"
    elif metrics["step_efficiency"] < 0.70:
        return "TOOL_EFFICIENCY"
    elif metrics["tool_latency_share"] > 0.65:
        return "TOOL_LATENCY"
    else:
        return "HEALTHY"
