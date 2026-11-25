"""
Lab 01 (SOLUTION): Cognitive Agent Engine (Memory, DAG Planner, Grounded Reflexion)
===================================================================================
Covers NCP-AAI Objectives 5.1, 5.2, 5.3, 5.4, 5.5.
"""

from __future__ import annotations

import math
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class MemoryEntry:
    mem_id: str
    content: str
    tokens: set[str]
    created_hour: float
    importance: float
    fact_key: str | None = None
    superseded: bool = False


def jaccard_similarity(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


class TimeWeightedMemory:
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
        if fact_key is not None:
            for e in self.entries:
                if not e.superseded and e.fact_key == fact_key:
                    e.superseded = True
        entry = MemoryEntry(
            mem_id=mem_id,
            content=content,
            tokens=set(content.lower().split()),
            created_hour=created_hour,
            importance=importance,
            fact_key=fact_key,
        )
        self.entries.append(entry)
        return entry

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
        q_tokens = set(query.lower().split())
        scored: list[tuple[MemoryEntry, float]] = []
        for e in self.entries:
            if e.superseded:
                continue
            rel = jaccard_similarity(q_tokens, e.tokens)
            rec = math.exp(-decay_rate * max(0.0, now_hours - e.created_hour))
            imp = e.importance / 10.0
            score = w_rel * rel + w_rec * rec + w_imp * imp
            scored.append((e, score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]


@dataclass
class PlanStep:
    step_id: str
    depends_on: list[str]
    fn: Callable[[dict[str, Any]], Any]


class DAGPlanExecutor:
    def execute(
        self,
        steps: list[PlanStep],
        checkpoint: dict[str, Any] | None = None,
    ) -> tuple[dict[str, Any], list[list[str]]]:
        state: dict[str, Any] = dict(checkpoint) if checkpoint else {}
        waves_executed: list[list[str]] = []
        remaining = {s.step_id: s for s in steps if s.step_id not in state}

        while remaining:
            ready = [s for s in remaining.values() if all(dep in state for dep in s.depends_on)]
            if not ready:
                raise ValueError("Cyclic dependency detected in plan DAG")

            snapshot = dict(state)
            with ThreadPoolExecutor(max_workers=len(ready)) as pool:
                futures = {s.step_id: pool.submit(s.fn, snapshot) for s in ready}
                for sid, fut in futures.items():
                    state[sid] = fut.result()
                    del remaining[sid]

            waves_executed.append(sorted(s.step_id for s in ready))

        return state, waves_executed


def run_grounded_reflexion(
    task: str,
    actor_fn: Callable[[str, list[str]], str],
    verifier_fn: Callable[[str], tuple[bool, str]],
    max_attempts: int = 3,
) -> dict[str, Any]:
    reflections: list[str] = []
    candidate = ""
    for attempt in range(1, max_attempts + 1):
        candidate = actor_fn(task, list(reflections))
        passed, feedback = verifier_fn(candidate)
        if passed:
            return {
                "success": True,
                "output": candidate,
                "attempts": attempt,
                "reflections": reflections,
            }
        reflections.append(feedback)
    return {
        "success": False,
        "output": candidate,
        "attempts": max_attempts,
        "reflections": reflections,
    }
