"""Automated assessment tests for Domain 04 Lab 01 (K8s NIM Auditor, HPA & GPU Planner)."""

from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from pathlib import Path


def _load_mod():
    target = os.getenv("LAB_TARGET", "starter")
    mod_path = Path(__file__).resolve().parent.parent / target / "capacity_planner.py"
    spec = importlib.util.spec_from_file_location("capacity_planner_under_test", mod_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class TestLab01K8sGPUAutoscaler(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_mod()

    def test_audit_catches_all_anti_patterns(self) -> None:
        bad = {
            "image": "nvcr.io/nim/meta/llama-3.1-70b-instruct:latest",
            "has_startup_probe": False,
            "has_readiness_probe": False,
            "hpa_metric": "cpu",
            "min_replicas": 1,
        }
        violations = self.mod.audit_k8s_nim_config(bad)
        self.assertEqual(
            violations,
            [
                "CPU_HPA_ANTI_PATTERN",
                "MISSING_READINESS_PROBE",
                "MISSING_STARTUP_PROBE",
                "NO_HA_BASELINE",
                "UNPINNED_IMAGE",
            ],
        )

        good = {
            "image": "nvcr.io/nim/nvidia/llama-3.1-nemotron-70b-instruct:1.3.0",
            "has_startup_probe": True,
            "has_readiness_probe": True,
            "hpa_metric": "nv_inference_queue_duration_us",
            "min_replicas": 2,
        }
        self.assertEqual(self.mod.audit_k8s_nim_config(good), [])

    def test_hpa_scaling_and_clamping(self) -> None:
        # 2 replicas, queue 120ms vs 50ms target -> ceil(2 * 2.4) = 5
        self.assertEqual(self.mod.compute_hpa_desired_replicas(2, 120_000, 50_000, min_replicas=2, max_replicas=8), 5)
        # Massive spike clamped to max_replicas=8
        self.assertEqual(self.mod.compute_hpa_desired_replicas(4, 500_000, 50_000, min_replicas=2, max_replicas=8), 8)
        # Quiet night clamped to HA min_replicas=2
        self.assertEqual(self.mod.compute_hpa_desired_replicas(4, 5_000, 50_000, min_replicas=2, max_replicas=8), 2)

    def test_fp8_and_dynamic_routing_slash_gpu_tco(self) -> None:
        # Naive: 100% traffic to FP16 70B at 80 RPS -> 8 replicas * 4 GPUs = 32 GPUs
        naive = self.mod.plan_gpu_fleet_cost(rps_peak=80.0, route_to_70b_share=1.0, fp8_enabled=False)
        self.assertEqual(naive["total_gpus"], 32)

        # Optimized: 25% to FP8 70B (20 RPS -> 2 replicas * 2 GPUs = 4 GPUs)
        #            75% to 8B MIG (60 RPS -> 2 replicas * 0.25 = ceil(0.5) = 1 GPU) -> 5 GPUs total!
        opt = self.mod.plan_gpu_fleet_cost(rps_peak=80.0, route_to_70b_share=0.25, fp8_enabled=True)
        self.assertEqual(opt["total_gpus"], 5)
        self.assertLess(opt["hourly_cost_usd"], naive["hourly_cost_usd"] * 0.20)


if __name__ == "__main__":
    unittest.main()
