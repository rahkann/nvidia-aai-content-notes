"""
Lab 01 (STARTER): Cognitive Agent Engine (Memory, DAG Planner, Grounded Reflexion)
==================================================================================
Covers NCP-AAI Objectives 5.1, 5.2, 5.3, 5.4, 5.5.
Complete the TODO blocks below, then verify with:
  LAB_TARGET=starter python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import math
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class MemoryEntry:
    mem_id: str
    content: str
    tokens: set[str]
    created_hour: float
    importance: float  # 1.0 .. 10.0
    fact_key: str | None = None
    superseded: bool = False


def jaccard_similarity(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


class TimeWeightedMemory:
    """Cognitive memory combining semantic relevance, exponential recency decay, importance, and conflict resolution."""

    def __init__(self) -> None:
        self.entries: list[MemoryEntry] = []

    def upsert_fact(
        self,
        mem_id: str,
        content: str,
        created_hour: float,
        importance: float,
        fact_key: str | None = None,
    ) -> MemoryEntry:
        """
        TODO (Objective 5.1):
        1. If `fact_key` is not None, mark any existing active entry with `e.fact_key == fact_key`
           as `e.superseded = True` (conflict resolution!).
        2. Tokenize `content` into lowercase word set `set(content.lower().split())`.
        3. Append and return the new `MemoryEntry`.
        """
        raise NotImplementedError("Implement TimeWeightedMemory.upsert_fact")

    def retrieve(
        self,
        query: str,
        now_hours: float,
        top_k: int = 3,
        w_rel: float = 0.5,
        w_rec: float = 0.3,
        w_imp: float = 0.2,
        decay_rate: float = 0.05,
    ) -> list[tuple[MemoryEntry, float]]:
        """
        TODO (Objective 5.1):
        Score every non-superseded entry:
          rel = jaccard_similarity(query_tokens, entry.tokens)
          rec = math.exp(-decay_rate * max(0.0, now_hours - entry.created_hour))
          imp = entry.importance / 10.0
          score = w_rel * rel + w_rec * rec + w_imp * imp
        Return top `top_k` `(entry, score)` pairs sorted descending by `score`.
        """
        raise NotImplementedError("Implement TimeWeightedMemory.retrieve")


@dataclass
class PlanStep:
    step_id: str
    depends_on: list[str]
    fn: Callable[[dict[str, Any]], Any]


class DAGPlanExecutor:
    """Executes multi-step plans wave-by-wave in parallel with durable checkpoint resume (Obj 5.3, 5.4)."""

    def execute(
        self,
        steps: list[PlanStep],
        checkpoint: dict[str, Any] | None = None,
    ) -> tuple[dict[str, Any], list[list[str]]]:
        """
        TODO (Objectives 5.3, 5.4):
        1. Initialize `state = dict(checkpoint) if checkpoint else {}` and `waves_executed: list[list[str]] = []`.
        2. Build `remaining = {s.step_id: s for s in steps if s.step_id not in state}`
           (skips already-checkpointed steps for crash/HITL resume!).
        3. While `remaining`:
           - Find all `ready` steps whose `depends_on` are all present in `state`.
           - If `ready` is empty -> raise `ValueError("Cyclic dependency detected in plan DAG")`.
           - Execute `ready` steps concurrently using `ThreadPoolExecutor(max_workers=len(ready))`,
             passing a snapshot `dict(state)` to each `s.fn`.
           - Write results into `state`, delete completed IDs from `remaining`,
             and append `sorted(s.step_id for s in ready)` to `waves_executed`.
        4. Return `(state, waves_executed)`.
        """
        raise NotImplementedError("Implement DAGPlanExecutor.execute")


def run_grounded_reflexion(
    task: str,
    actor_fn: Callable[[str, list[str]], str],
    verifier_fn: Callable[[str], tuple[bool, str]],
    max_attempts: int = 3,
) -> dict[str, Any]:
    """
    TODO (Objectives 5.2, 5.5):
    Run bounded Reflexion grounded by `verifier_fn`:
    - Maintain `reflections: list[str] = []`.
    - For `attempt` in `1..max_attempts`:
      * `candidate = actor_fn(task, list(reflections))`
      * `passed, feedback = verifier_fn(candidate)`
      * If `passed`: return `{"success": True, "output": candidate, "attempts": attempt, "reflections": reflections}`
      * Else: append `feedback` to `reflections`.
    - Return `{"success": False, "output": candidate, "attempts": max_attempts, "reflections": reflections}`.
    """
    raise NotImplementedError("Implement run_grounded_reflexion")
