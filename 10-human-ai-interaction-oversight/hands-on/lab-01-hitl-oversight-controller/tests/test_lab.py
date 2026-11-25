"""Automated assessment tests for Domain 10 Lab 01 (HITL Oversight Controller)."""

from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from pathlib import Path


def _load_mod():
    target = os.getenv("LAB_TARGET", "starter")
    mod_path = Path(__file__).resolve().parent.parent / target / "hitl_controller.py"
    spec = importlib.util.spec_from_file_location("hitl_controller_under_test", mod_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class TestLab01HITLOversight(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_mod()

    def test_selective_autonomy_tier_routing(self) -> None:
        self.assertEqual(self.mod.route_autonomy_tier(20.0, 0.95, False), "AUTO_EXECUTE")
        self.assertEqual(self.mod.route_autonomy_tier(150.0, 0.90, False), "HOTL_AUDIT")
        self.assertEqual(self.mod.route_autonomy_tier(800.0, 0.95, False), "HITL_APPROVAL_REQUIRED")
        self.assertEqual(self.mod.route_autonomy_tier(20.0, 0.60, False), "HITL_APPROVAL_REQUIRED")
        self.assertEqual(self.mod.route_autonomy_tier(25000.0, 0.99, True), "HUMAN_ONLY_BLOCKED")

    def test_checkpoint_edit_captures_flywheel_delta(self) -> None:
        wf = self.mod.HITLWorkflow()
        cp = self.mod.PendingCheckpoint(
            checkpoint_id="cp_1",
            trace_id="tr_99",
            proposed_action="issue_refund",
            proposed_args={"order_id": "ORD-1", "amount": 750.0},
            rationale="VIP delay >5 days",
        )
        wf.pause_for_review(cp)
        rec = wf.resolve_checkpoint("cp_1", "sup_alice", "EDIT_AND_APPROVE", {"order_id": "ORD-1", "amount": 500.0})
        self.assertEqual(rec["status"], "EXECUTED_WITH_EDIT")
        self.assertEqual(rec["final_args"]["amount"], 500.0)
        self.assertEqual(len(wf.flywheel_pairs), 1)
        self.assertEqual(wf.flywheel_pairs[0]["rejected"]["amount"], 750.0)
        self.assertEqual(wf.flywheel_pairs[0]["chosen"]["amount"], 500.0)

    def test_automation_bias_detector(self) -> None:
        self.assertTrue(self.mod.detect_automation_bias(override_rate=0.005, known_model_error_rate=0.12))
        self.assertFalse(self.mod.detect_automation_bias(override_rate=0.10, known_model_error_rate=0.12))


if __name__ == "__main__":
    unittest.main()
