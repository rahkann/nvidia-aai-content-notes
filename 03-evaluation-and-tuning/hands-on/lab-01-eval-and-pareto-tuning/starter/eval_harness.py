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
    raise NotImplementedError("Implement recall_at_k")


def mrr(ranked_lists: list[list[str]], relevant_sets: list[set[str]]) -> float:
    """
    TODO (Objective 3.1):
    Compute Mean Reciprocal Rank across all queries:
    For each (retrieved, rel_set), find the 1-indexed rank of the FIRST doc in `rel_set`
    (reciprocal rank = 1 / rank, or 0.0 if none found). Return the mean across queries.
    """
    raise NotImplementedError("Implement mrr")


def ndcg_at_k(retrieved_ids: list[str], relevance_grades: dict[str, int], k: int) -> float:
    """
    TODO (Objective 3.1):
    Compute NDCG@K using graded relevance:
      DCG@K = sum((2**rel - 1) / log2(i + 1) for i in 1..K)
      IDCG@K = DCG@K of the ideal ordering (all grades sorted descending, top k)
    Return 0.0 if IDCG@K == 0.
    """
    raise NotImplementedError("Implement ndcg_at_k")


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
    raise NotImplementedError("Implement check_stratified_regression_gate")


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
    raise NotImplementedError("Implement select_pareto_optimal")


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
    raise NotImplementedError("Implement diagnose_bottleneck")
