"""Automated assessment tests for Domain 05 Lab 01 (Cognitive Engine)."""

from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from pathlib import Path


def _load_mod():
    target = os.getenv("LAB_TARGET", "starter")
    mod_path = Path(__file__).resolve().parent.parent / target / "cognitive_engine.py"
    spec = importlib.util.spec_from_file_location("cognitive_engine_under_test", mod_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class TestLab01CognitiveEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_mod()

    def test_time_weighted_memory_conflict_resolution_and_recency(self) -> None:
        mem = self.mod.TimeWeightedMemory()
        mem.upsert_fact("m1", "project deadline is january", created_hour=0.0, importance=8.0, fact_key="deadline")
        mem.upsert_fact("m2", "project deadline is march", created_hour=48.0, importance=8.0, fact_key="deadline")
        mem.upsert_fact("m3", "user greeted assistant", created_hour=49.0, importance=1.0)

        results = mem.retrieve("project deadline", now_hours=50.0, top_k=2)
        ids = [e.mem_id for e, _ in results]
        self.assertNotIn("m1", ids)  # Superseded fact must NOT appear!
        self.assertEqual(ids[0], "m2")

    def test_dag_executor_parallel_waves_and_checkpoint_resume(self) -> None:
        P = self.mod.PlanStep
        calls: list[str] = []
        steps = [
            P("fetch_sec", [], lambda s: (calls.append("sec"), "SEC_10K")[1]),
            P("fetch_news", [], lambda s: (calls.append("news"), "NEWS_OK")[1]),
            P("synthesize", ["fetch_sec", "fetch_news"], lambda s: f"{s['fetch_sec']}+{s['fetch_news']}"),
        ]
        ex = self.mod.DAGPlanExecutor()
        state, waves = ex.execute(steps)
        self.assertEqual(waves, [["fetch_news", "fetch_sec"], ["synthesize"]])
        self.assertEqual(state["synthesize"], "SEC_10K+NEWS_OK")

        # Resume from checkpoint where fetch_sec & fetch_news already succeeded
        calls.clear()
        resumed_state, resumed_waves = ex.execute(steps, checkpoint={"fetch_sec": "CACHED_SEC", "fetch_news": "CACHED_NEWS"})
        self.assertEqual(calls, [])  # Never re-executed completed steps!
        self.assertEqual(resumed_waves, [["synthesize"]])
        self.assertEqual(resumed_state["synthesize"], "CACHED_SEC+CACHED_NEWS")

    def test_dag_executor_detects_cycle(self) -> None:
        P = self.mod.PlanStep
        cyclic = [P("a", ["b"], lambda s: 1), P("b", ["a"], lambda s: 2)]
        with self.assertRaises(ValueError):
            self.mod.DAGPlanExecutor().execute(cyclic)

    def test_grounded_reflexion_self_corrects_on_verifier_feedback(self) -> None:
        def actor(task: str, reflections: list[str]) -> str:
            if not reflections:
                return "SELECT * FROM orders"  # Missing LIMIT
            if "LIMIT" in reflections[-1]:
                return "SELECT * FROM orders LIMIT 10"
            return "bad"

        def sql_verifier(sql: str) -> tuple[bool, str]:
            if "LIMIT" not in sql:
                return False, "Missing LIMIT clause for safety"
            return True, "OK"

        res = self.mod.run_grounded_reflexion("List orders", actor, sql_verifier, max_attempts=3)
        self.assertTrue(res["success"])
        self.assertEqual(res["attempts"], 2)
        self.assertIn("LIMIT 10", res["output"])
        self.assertEqual(len(res["reflections"]), 1)


if __name__ == "__main__":
    unittest.main()
