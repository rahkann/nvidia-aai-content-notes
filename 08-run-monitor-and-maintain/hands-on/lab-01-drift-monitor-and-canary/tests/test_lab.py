"""Automated assessment tests for Domain 08 Lab 01 (Drift Monitor, Canary Gate, RCA)."""

from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from pathlib import Path


def _load_mod():
    target = os.getenv("LAB_TARGET", "starter")
    mod_path = Path(__file__).resolve().parent.parent / target / "monitor.py"
    spec = importlib.util.spec_from_file_location("monitor_under_test", mod_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class TestLab01Monitor(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_mod()

    def test_psi_stable_and_significant_drift(self) -> None:
        psi_s, st_s = self.mod.compute_psi([0.25, 0.25, 0.25, 0.25], [0.24, 0.26, 0.25, 0.25])
        self.assertEqual(st_s, "STABLE")
        self.assertLess(psi_s, 0.1)

        psi_d, st_d = self.mod.compute_psi([0.50, 0.30, 0.15, 0.05], [0.10, 0.20, 0.35, 0.35])
        self.assertEqual(st_d, "SIGNIFICANT_DRIFT")
        self.assertGreater(psi_d, 0.25)

    def test_canary_gate_promote_and_rollback(self) -> None:
        base = {"error_rate": 0.005, "p95_latency_ms": 1200.0, "faithfulness": 0.92}
        good = {"error_rate": 0.006, "p95_latency_ms": 1350.0, "faithfulness": 0.93}
        self.assertEqual(self.mod.evaluate_canary_gate(base, good), ("PROMOTE", []))

        bad = {"error_rate": 0.030, "p95_latency_ms": 1800.0, "faithfulness": 0.85}
        decision, reasons = self.mod.evaluate_canary_gate(base, bad)
        self.assertEqual(decision, "ROLLBACK")
        self.assertEqual(reasons, ["ERROR_RATE_SPIKE", "FAITHFULNESS_DROP", "LATENCY_REGRESSION"])

    def test_trtllm_rca_classifier(self) -> None:
        self.assertEqual(
            self.mod.diagnose_trtllm_log("[TensorRT-LLM] [ERROR] The KV cache memory pool allocation failed"),
            "KV_CACHE_OOM",
        )
        self.assertEqual(
            self.mod.diagnose_trtllm_log("AssertionError: Engine file is incompatible with current runtime"),
            "ENGINE_VERSION_MISMATCH",
        )
        self.assertEqual(
            self.mod.diagnose_trtllm_log("NCCL WARN Call to connect returned Connection refused"),
            "NCCL_HANG",
        )
        self.assertEqual(
            self.mod.diagnose_trtllm_log("NVRM: Xid (PCI:0000:10:00): 79, GPU has fallen off the bus"),
            "GPU_XID_HARDWARE_FAULT",
        )


if __name__ == "__main__":
    unittest.main()
