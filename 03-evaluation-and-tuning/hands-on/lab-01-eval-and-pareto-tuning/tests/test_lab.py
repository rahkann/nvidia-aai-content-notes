"""Automated assessment tests for Domain 03 Lab 01 (Eval Harness & Pareto Selector)."""

from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from pathlib import Path


def _load_mod():
    target = os.getenv("LAB_TARGET", "starter")
    mod_path = Path(__file__).resolve().parent.parent / target / "eval_harness.py"
    spec = importlib.util.spec_from_file_location("eval_harness_under_test", mod_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class TestLab01EvalHarness(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_mod()

    def test_ir_metrics_recall_mrr_ndcg(self) -> None:
        # Recall@3
        r3 = self.mod.recall_at_k(["d1", "d2", "d3", "d4"], {"d2", "d4"}, k=3)
        self.assertAlmostEqual(r3, 0.5)

        # MRR: rank 1 -> 1.0, rank 4 -> 0.25 => mean = 0.625
        m = self.mod.mrr([["a", "b"], ["x", "y", "z", "hit"]], [{"a"}, {"hit"}])
        self.assertAlmostEqual(m, 0.625)

        # NDCG@3: ideal ordering yields 1.0; reversed ordering < 1.0
        grades = {"d1": 3, "d2": 2, "d3": 0}
        self.assertAlmostEqual(self.mod.ndcg_at_k(["d1", "d2", "d3"], grades, k=3), 1.0)
        self.assertLess(self.mod.ndcg_at_k(["d3", "d2", "d1"], grades, k=3), 0.75)

    def test_stratified_regression_gate_catches_masked_drop(self) -> None:
        base = {"faq": 0.85, "multi_hop": 0.82, "abstention": 0.90}
        # Overall average went up, but multi_hop dropped by 0.11!
        cand = {"faq": 0.96, "multi_hop": 0.71, "abstention": 0.92}
        passed, regs = self.mod.check_stratified_regression_gate(base, cand, max_drop=0.03)
        self.assertFalse(passed)
        self.assertEqual(regs, ["multi_hop"])

    def test_pareto_frontier_filters_sla_and_dominated(self) -> None:
        C = self.mod.AgentCandidate
        cands = [
            C("8B_fast", accuracy=0.80, p95_latency_ms=900, cost_per_1k=0.40),
            C("8B_dominated", accuracy=0.78, p95_latency_ms=1100, cost_per_1k=0.50),
            C("Dynamic_Hybrid", accuracy=0.91, p95_latency_ms=1800, cost_per_1k=1.15),
            C("70B_too_slow", accuracy=0.94, p95_latency_ms=4800, cost_per_1k=4.20),
        ]
        front = self.mod.select_pareto_optimal(cands, max_latency_ms=2500, max_cost_per_1k=2.00)
        names = [c.name for c in front]
        self.assertEqual(names, ["Dynamic_Hybrid", "8B_fast"])

    def test_diagnose_bottleneck_priority(self) -> None:
        # High recall & MRR, low faithfulness -> GENERATION_FAITHFULNESS
        self.assertEqual(
            self.mod.diagnose_bottleneck(
                {"recall_at_5": 0.94, "mrr": 0.89, "faithfulness": 0.58, "step_efficiency": 0.90, "tool_latency_share": 0.20}
            ),
            "GENERATION_FAITHFULNESS",
        )
        # Everything healthy except sequential tool latency
        self.assertEqual(
            self.mod.diagnose_bottleneck(
                {"recall_at_5": 0.92, "mrr": 0.85, "faithfulness": 0.91, "step_efficiency": 0.88, "tool_latency_share": 0.82}
            ),
            "TOOL_LATENCY",
        )


if __name__ == "__main__":
    unittest.main()
