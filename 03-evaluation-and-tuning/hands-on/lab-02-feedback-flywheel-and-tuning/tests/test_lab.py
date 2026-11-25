"""Automated assessment tests for Domain 03 Lab 02 (Data Flywheel & Routing Tuner)."""

from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from pathlib import Path


def _load_mod():
    target = os.getenv("LAB_TARGET", "starter")
    mod_path = Path(__file__).resolve().parent.parent / target / "flywheel.py"
    spec = importlib.util.spec_from_file_location("flywheel_under_test", mod_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class TestLab02Flywheel(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_mod()

    def test_pii_scrubbing(self) -> None:
        raw = "Contact alice.chen@corp.io with SSN 123-45-6789 immediately."
        cleaned = self.mod.scrub_pii(raw)
        self.assertNotIn("alice.chen@corp.io", cleaned)
        self.assertNotIn("123-45-6789", cleaned)
        self.assertIn("[REDACTED_EMAIL]", cleaned)
        self.assertIn("[REDACTED_SSN]", cleaned)

    def test_dpo_pairs_filter_unvetted_and_scrub_pii(self) -> None:
        F = self.mod.FeedbackItem
        items = [
            F("t1", "User john@a.com asked refund", "Approved $999", -1, "POLICY_ERROR", "domain_sme", "Escalate >$500 for john@a.com"),
            F("t2", "Trolling user", "Correct answer", -1, "TONE", "end_user", "Give me free GPU"),  # Must be excluded!
            F("t3", "Good query", "Great answer", +1, "OK", "domain_sme", ""),
            F("t4", "Missing retrieval", "Hallucinated", -1, "RETRIEVAL_MISS", "domain_sme", ""),  # No expected_output
        ]
        fw = self.mod.FeedbackFlywheel(items)
        pairs = fw.build_dpo_pairs()
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0]["trace_id"], "t1")
        self.assertNotIn("john@a.com", pairs[0]["prompt"])
        self.assertNotIn("john@a.com", pairs[0]["chosen"])

    def test_failure_clustering_descending(self) -> None:
        F = self.mod.FeedbackItem
        items = [
            F("1", "p", "o", -1, "RETRIEVAL_MISS", "end_user"),
            F("2", "p", "o", -1, "RETRIEVAL_MISS", "domain_sme"),
            F("3", "p", "o", -1, "WRONG_TOOL", "domain_sme"),
            F("4", "p", "o", +1, "RETRIEVAL_MISS", "end_user"),  # Positive -> ignored
        ]
        clusters = self.mod.FeedbackFlywheel(items).cluster_failures()
        self.assertEqual(clusters, [("RETRIEVAL_MISS", 2), ("WRONG_TOOL", 1)])

    def test_routing_threshold_optimizer_respects_sla(self) -> None:
        Q = self.mod.QueryProfile
        queries = [
            Q("q1", complexity=0.1, acc_8b=0.95, acc_70b=0.96),
            Q("q2", complexity=0.3, acc_8b=0.92, acc_70b=0.95),
            Q("q3", complexity=0.7, acc_8b=0.50, acc_70b=0.94),
            Q("q4", complexity=0.9, acc_8b=0.40, acc_70b=0.95),
        ]
        # t=0.0 sends all 4 to 70B (lat=2400 -> violates 1500ms SLA!)
        # t=0.5 sends 2 to 8B & 2 to 70B (lat=1400 <= 1500, acc=0.94) -> OPTIMAL!
        # t=1.0 sends all 4 to 8B (lat=400, acc=0.6925)
        best = self.mod.optimize_routing_threshold(
            queries=queries,
            thresholds=[0.0, 0.5, 0.8, 1.0],
            max_avg_latency_ms=1500.0,
            max_avg_cost=0.0030,
        )
        self.assertIsNotNone(best)
        assert best is not None
        self.assertEqual(best["threshold"], 0.5)
        self.assertGreaterEqual(best["accuracy"], 0.93)


if __name__ == "__main__":
    unittest.main()
