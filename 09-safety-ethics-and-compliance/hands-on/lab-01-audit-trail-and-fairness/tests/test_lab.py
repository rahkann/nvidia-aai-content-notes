"""Automated assessment tests for Domain 09 Lab 01 (Audit Trail, Fairness, EU AI Act)."""

from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from pathlib import Path


def _load_mod():
    target = os.getenv("LAB_TARGET", "starter")
    mod_path = Path(__file__).resolve().parent.parent / target / "compliance_engine.py"
    spec = importlib.util.spec_from_file_location("compliance_engine_under_test", mod_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class TestLab01Compliance(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_mod()

    def test_hash_chained_audit_log_detects_tampering(self) -> None:
        log = self.mod.TamperEvidentAuditLog()
        log.append("tr_1", "user_a", "lookup_order", "ALLOWED")
        log.append("tr_2", "user_a", "issue_refund", "BLOCKED_OVER_500")
        self.assertTrue(log.verify_integrity())

        # Post-hoc tampering must immediately fail integrity check!
        log.entries[0]["outcome"] = "TAMPERED"
        self.assertFalse(log.verify_integrity())

    def test_counterfactual_fairness_auditor(self) -> None:
        fair = [("A", True), ("A", True), ("B", True), ("B", True)]
        self.assertTrue(self.mod.check_counterfactual_fairness(fair, max_gap=0.05)["passed"])

        biased = [("A", True), ("A", True), ("B", False), ("B", True)]  # 1.0 vs 0.5 -> gap 0.5
        res = self.mod.check_counterfactual_fairness(biased, max_gap=0.05)
        self.assertFalse(res["passed"])
        self.assertAlmostEqual(res["parity_gap"], 0.5)

    def test_eu_ai_act_risk_classifier(self) -> None:
        self.assertEqual(self.mod.classify_eu_ai_act_tier("Government social scoring system"), "UNACCEPTABLE")
        self.assertEqual(self.mod.classify_eu_ai_act_tier("Automated hiring and credit scoring agent"), "HIGH_RISK")
        self.assertEqual(self.mod.classify_eu_ai_act_tier("Customer FAQ chatbot"), "LIMITED_RISK")
        self.assertEqual(self.mod.classify_eu_ai_act_tier("Email spam filter"), "MINIMAL_RISK")


if __name__ == "__main__":
    unittest.main()
