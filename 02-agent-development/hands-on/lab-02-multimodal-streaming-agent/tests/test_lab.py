"""Automated assessment tests for Domain 02 Lab 02 (Multimodal Streaming + Trajectory Eval)."""

from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from pathlib import Path


def _load_mod():
    target = os.getenv("LAB_TARGET", "starter")
    mod_path = Path(__file__).resolve().parent.parent / target / "multimodal_agent.py"
    spec = importlib.util.spec_from_file_location("multimodal_agent_under_test", mod_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class TestLab02MultimodalStreaming(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_mod()

    def test_multimodal_describer_pipeline_dispatches_all_modalities(self) -> None:
        pipe = self.mod.MultimodalDescriberPipeline()
        chunks = pipe.ingest(
            [
                self.mod.MultimodalAsset("1", "text", "Plain policy text"),
                self.mod.MultimodalAsset("2", "chart", "Q3: $30.8B"),
                self.mod.MultimodalAsset("3", "image", "Rack diagram"),
                self.mod.MultimodalAsset("4", "audio", "Earnings call clip"),
            ]
        )
        self.assertEqual(len(chunks), 4)
        self.assertIn("DePlot", chunks[1].normalized_text)
        self.assertIn("NeVA", chunks[2].normalized_text)
        self.assertIn("Riva", chunks[3].normalized_text)

        with self.assertRaises(ValueError):
            pipe.ingest([self.mod.MultimodalAsset("5", "hologram", "invalid")])

    def test_slot_filling_interrupt_prevents_hallucination(self) -> None:
        agent = self.mod.StreamingConversationAgent(chunks=[], demo=True)
        events = list(agent.stream_turn("Summarize revenue", slots={}, required_slots=["quarter"]))
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].event_type, "interrupt")
        self.assertEqual(events[0].data["missing_slots"], ["quarter"])

    def test_typed_sse_stream_order_and_feedback_binding(self) -> None:
        pipe = self.mod.MultimodalDescriberPipeline()
        chunks = pipe.ingest([self.mod.MultimodalAsset("c1", "chart", "Q3: $30.8B")])
        agent = self.mod.StreamingConversationAgent(chunks=chunks, demo=True)

        events = list(agent.stream_turn("Summarize Q3", slots={"quarter": "Q3"}, required_slots=["quarter"]))
        self.assertEqual(events[0].event_type, "status")
        self.assertEqual(events[-1].event_type, "done")
        tokens = [e for e in events if e.event_type == "token"]
        self.assertGreater(len(tokens), 3)

        trace_id = events[-1].data["trace_id"]
        self.assertTrue(trace_id.startswith("tr_"))
        self.assertEqual(events[-1].data["modalities_used"], ["chart"])

        rec = agent.record_feedback(trace_id, rating=1, reason="Accurate chart numbers")
        self.assertEqual(rec.trace_id, trace_id)
        self.assertEqual(len(agent.feedback_log), 1)

    def test_trajectory_evaluator_metrics(self) -> None:
        # Perfect trajectory
        m1 = self.mod.evaluate_trajectory(["search_policy", "get_orders"], ["search_policy", "get_orders"], optimal_steps=2)
        self.assertEqual(m1, {"tool_precision": 1.0, "tool_recall": 1.0, "step_efficiency": 1.0})

        # Noisy / thrashing trajectory (called extra wrong tool + duplicate call)
        m2 = self.mod.evaluate_trajectory(
            expected_tools=["search_policy", "get_orders"],
            actual_tools=["search_web", "search_policy", "search_policy", "get_orders"],
            optimal_steps=2,
        )
        self.assertAlmostEqual(m2["tool_precision"], 0.667)
        self.assertAlmostEqual(m2["tool_recall"], 1.0)
        self.assertAlmostEqual(m2["step_efficiency"], 0.5)


if __name__ == "__main__":
    unittest.main()
