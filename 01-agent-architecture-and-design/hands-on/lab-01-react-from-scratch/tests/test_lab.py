"""Automated assessment tests for Lab 01 (works with both `pytest` and `python3 -m unittest`)."""

from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from pathlib import Path


def _load_react_module():
    target = os.getenv("LAB_TARGET", "starter")
    lab_root = Path(__file__).resolve().parent.parent
    mod_path = lab_root / target / "react_agent.py"
    spec = importlib.util.spec_from_file_location("react_agent_under_test", mod_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class TestLab01ReActAgent(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_react_module()

    def test_call_signature_order_invariant(self) -> None:
        agent = self.mod.ReActAgent(demo=True)
        h1 = agent._call_signature("lookup", {"a": 1, "b": 2})
        h2 = agent._call_signature("lookup", {"b": 2, "a": 1})
        self.assertEqual(h1, h2)
        self.assertEqual(len(h1), 64)  # SHA-256 hex

    def test_loop_detection_blocks_duplicate_call(self) -> None:
        agent = self.mod.ReActAgent(demo=True)
        first = agent._execute_tool("lookup_customer_by_id", {"customer_id": "CUST-WRONG"})
        self.assertIn("error", first)
        self.assertNotIn("LOOP_DETECTED", first["error"])

        second = agent._execute_tool("lookup_customer_by_id", {"customer_id": "CUST-WRONG"})
        self.assertIn("error", second)
        self.assertIn("LOOP_DETECTED", second["error"])

    def test_unknown_tool_and_bad_args_return_structured_errors(self) -> None:
        agent = self.mod.ReActAgent(demo=True)
        res_unknown = agent._execute_tool("non_existent_tool", {})
        self.assertIn("error", res_unknown)

        res_bad_args = agent._execute_tool("lookup_customer_by_id", {"wrong_param": "123"})
        self.assertIn("error", res_bad_args)

    def test_demo_run_recovers_and_records_trace(self) -> None:
        agent = self.mod.ReActAgent(max_iterations=6, demo=True)
        answer = agent.run("Check my order for CUST-WRONG / priya.nair@example.com")
        self.assertIn("ORD-4421", answer)
        self.assertIn("100", answer)
        self.assertGreaterEqual(len(agent.trace), 4)

    def test_max_iterations_escalates_gracefully(self) -> None:
        agent = self.mod.ReActAgent(max_iterations=2, demo=True)
        answer = agent.run("Check my order")
        self.assertIn("Escalating", answer)


if __name__ == "__main__":
    unittest.main()
