"""Automated assessment tests for Domain 02 Lab 01 (Resilient Tool Layer)."""

from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from pathlib import Path


def _load_mod():
    target = os.getenv("LAB_TARGET", "starter")
    mod_path = Path(__file__).resolve().parent.parent / target / "resilience.py"
    spec = importlib.util.spec_from_file_location("resilience_under_test", mod_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class TestLab01Resilience(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_mod()

    def test_retry_recovers_from_transient_fault_with_jitter(self) -> None:
        calls = {"n": 0}
        sleeps: list[float] = []

        def flaky():
            calls["n"] += 1
            if calls["n"] < 3:
                raise self.mod.TransientFault("HTTP 429 rate limited")
            return "ok"

        res = self.mod.retry_with_backoff_jitter(
            flaky,
            max_retries=3,
            base_delay=0.1,
            max_delay=1.0,
            sleep_fn=sleeps.append,
            rng_fn=lambda lo, hi: hi * 0.5,
        )
        self.assertEqual(res, "ok")
        self.assertEqual(calls["n"], 3)
        self.assertEqual(len(sleeps), 2)
        self.assertAlmostEqual(sleeps[0], 0.05)
        self.assertAlmostEqual(sleeps[1], 0.10)

    def test_retry_never_retries_permanent_fault(self) -> None:
        calls = {"n": 0}

        def bad_req():
            calls["n"] += 1
            raise self.mod.PermanentFault("HTTP 400 invalid schema")

        with self.assertRaises(self.mod.PermanentFault):
            self.mod.retry_with_backoff_jitter(bad_req, max_retries=4, sleep_fn=lambda _: None)
        self.assertEqual(calls["n"], 1)

    def test_circuit_breaker_full_state_machine(self) -> None:
        now = {"t": 100.0}
        cb = self.mod.CircuitBreaker(failure_threshold=2, recovery_timeout=10.0, clock_fn=lambda: now["t"])

        # 2 failures -> trips CLOSED -> OPEN
        for _ in range(2):
            with self.assertRaises(self.mod.TransientFault):
                cb.call(lambda: (_ for _ in ()).throw(self.mod.TransientFault("503")))
        self.assertEqual(cb.state, self.mod.BreakerState.OPEN)

        # Fail fast while OPEN
        with self.assertRaises(self.mod.CircuitOpenError):
            cb.call(lambda: "should not run")

        # Advance clock past cooldown -> HALF_OPEN probe fails -> back to OPEN
        now["t"] = 115.0
        with self.assertRaises(self.mod.TransientFault):
            cb.call(lambda: (_ for _ in ()).throw(self.mod.TransientFault("still down")))
        self.assertEqual(cb.state, self.mod.BreakerState.OPEN)

        # Advance clock again -> HALF_OPEN probe succeeds -> CLOSED
        now["t"] = 130.0
        self.assertEqual(cb.call(lambda: "healthy"), "healthy")
        self.assertEqual(cb.state, self.mod.BreakerState.CLOSED)
        self.assertEqual(cb.failure_count, 0)

    def test_idempotent_executor_prevents_duplicate_side_effects(self) -> None:
        cb = self.mod.CircuitBreaker(failure_threshold=3)
        ex = self.mod.IdempotentToolExecutor(cb)
        charges = {"count": 0}

        def issue_refund():
            charges["count"] += 1
            return {"refund_id": "REF-1", "amount": 50.0}

        r1 = ex.execute_with_fallback("refund:ORD-1", issue_refund, lambda: {"status": "queued"})
        r2 = ex.execute_with_fallback("refund:ORD-1", issue_refund, lambda: {"status": "queued"})
        self.assertEqual(r1, r2)
        self.assertEqual(charges["count"], 1)  # Executed ONCE despite 2 calls!

    def test_graceful_fallback_when_circuit_open(self) -> None:
        now = {"t": 0.0}
        cb = self.mod.CircuitBreaker(failure_threshold=1, recovery_timeout=60.0, clock_fn=lambda: now["t"])
        ex = self.mod.IdempotentToolExecutor(cb)

        res = ex.execute_with_fallback(
            "price:SKU-9",
            primary_fn=lambda: (_ for _ in ()).throw(self.mod.TransientFault("down")),
            fallback_fn=lambda: {"price": 199.0, "source": "cached_snapshot"},
            max_retries=1,
        )
        self.assertTrue(res["degraded"])
        self.assertEqual(res["source"], "cached_snapshot")
        self.assertEqual(cb.state, self.mod.BreakerState.OPEN)


if __name__ == "__main__":
    unittest.main()
