"""Automated assessment tests for Lab 02 (works with both `pytest` and `python3 -m unittest`)."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


def _import_target_dir():
    target = os.getenv("LAB_TARGET", "starter")
    target_dir = Path(__file__).resolve().parent.parent / target
    sys.path.insert(0, str(target_dir))
    return target_dir


_import_target_dir()
import knowledge_graph  # noqa: E402
import llm_router  # noqa: E402
import memory  # noqa: E402
import models  # noqa: E402
import run_fraud_mas  # noqa: E402


class TestDynamicNIMRouter(unittest.TestCase):
    def test_dotenv_models_are_loaded_before_selection(self) -> None:
        def load_test_env() -> None:
            os.environ["NVIDIA_API_KEY"] = "test-key"
            os.environ["NVIDIA_FAST_MODEL"] = "test/fast"
            os.environ["NVIDIA_LLM_MODEL"] = "test/deep"

        with (
            patch.dict(os.environ, {}, clear=True),
            patch("dotenv.load_dotenv", side_effect=load_test_env),
            patch("openai.OpenAI") as client,
        ):
            router = llm_router.DynamicNIMRouter()
            completion = client.return_value.chat.completions.create
            completion.return_value.choices[0].message.content = "Explanation"
            model, text = router.complete("fast", "System", "User", "Fallback")
            self.assertEqual(model, "test/fast")
            self.assertEqual(text, "Explanation")
            self.assertEqual(router.deep_model, "test/deep")
            self.assertEqual(
                completion.call_args.kwargs["model"],
                "test/fast",
            )

    def test_demo_does_not_load_dotenv_or_create_client(self) -> None:
        with patch("dotenv.load_dotenv") as load_env, patch("openai.OpenAI") as client:
            router = llm_router.DynamicNIMRouter(demo=True)
            model, text = router.complete("fast", "System", "User", "Offline explanation")
            self.assertEqual(model, f"{router.fast_model} [demo]")
            self.assertEqual(text, "Offline explanation")
            load_env.assert_not_called()
            client.assert_not_called()


class TestLab02FraudMAS(unittest.TestCase):
    def test_a2a_hop_guard_raises_on_loop(self) -> None:
        ok = models.AgentMessage(
            sender="A", recipient="B", intent=models.Performative.INFORM,
            payload={}, correlation_id="c1", hop_count=10, max_hops=10,
        )
        ok.validate_hop()  # Should not raise

        bad = models.AgentMessage(
            sender="A", recipient="B", intent=models.Performative.INFORM,
            payload={}, correlation_id="c1", hop_count=11, max_hops=10,
        )
        with self.assertRaises(RuntimeError):
            bad.validate_hop()

    def test_knowledge_graph_2hop_ring_and_supernode_guard(self) -> None:
        kg = knowledge_graph.FraudKnowledgeGraph()
        finding = kg.investigate_k_hops(["USR-101", "DEV-991", "MER-SHELL"], max_hops=2)
        self.assertIn("USR-666", finding.linked_fraudsters)
        self.assertGreaterEqual(finding.graph_risk_score, 0.85)
        self.assertTrue(any("DEV-991" in p and "USR-666" in p for p in finding.flagged_paths))

        # Super-node guard: attach 30 dummy nodes to a hub and verify it is skipped
        kg.add_node("HUB-SUPER", "Country")
        kg.add_node("USR-CLEAN", "User", flagged_fraud=False)
        kg.add_edge("USR-CLEAN", "IN_COUNTRY", "HUB-SUPER")
        kg.add_edge("USR-666", "IN_COUNTRY", "HUB-SUPER")
        for i in range(30):
            nid = f"DUMMY-{i}"
            kg.add_node(nid, "User")
            kg.add_edge(nid, "IN_COUNTRY", "HUB-SUPER")
        clean_finding = kg.investigate_k_hops(["USR-CLEAN"], max_hops=2, max_degree_guard=25)
        self.assertEqual(clean_finding.linked_fraudsters, [])

    def test_memory_user_isolation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = memory.FraudMemoryStore(Path(tmp) / "mem.sqlite3")
            store.record_feedback("TX-1", "USR-101", "HARD_BLOCK", "CONFIRMED", "Ring device DEV-991")
            store.record_feedback("TX-2", "USR-202", "APPROVE", "OK", "Normal coffee")

            u101 = store.get_recent_lessons("USR-101")
            u202 = store.get_recent_lessons("USR-202")
            self.assertEqual(len(u101), 1)
            self.assertEqual(u101[0]["tx_id"], "TX-1")
            self.assertEqual(len(u202), 1)
            self.assertEqual(u202[0]["tx_id"], "TX-2")
            store.close()

    def test_decision_recommender_vip_logic_tree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            orch = run_fraud_mas.FraudDetectionOrchestrator(Path(tmp) / "m.sqlite3", demo=True)
            ctx_vip = {"entity_profile": {"customer_tier": "VIP"}, "episodic_lessons": []}
            ctx_std = {"entity_profile": {"customer_tier": "STANDARD"}, "episodic_lessons": []}

            m_vip = orch.agent_decision_recommender(ctx_vip, {"fused_risk_score": 0.65}, "c1")
            m_std = orch.agent_decision_recommender(ctx_std, {"fused_risk_score": 0.65}, "c2")
            self.assertEqual(m_vip.payload["recommended_action"], "MANUAL_REVIEW")
            self.assertEqual(m_std.payload["recommended_action"], "SOFT_DECLINE_OTP")
            orch.memory.close()

    def test_end_to_end_investigation_and_feedback_loop(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "m.sqlite3"
            orch = run_fraud_mas.FraudDetectionOrchestrator(db, demo=True)
            tx_clean = models.Transaction("TX-1001", "USR-202", 38.50, "MER-COFFEE", "DEV-202", "US", "5814", 1)
            tx_ring = models.Transaction("TX-2002", "USR-101", 480.00, "MER-SHELL", "DEV-991", "NG", "5732", 5)

            r1 = orch.investigate(tx_clean)
            r2 = orch.investigate(tx_ring)
            self.assertEqual(r1["decision"], "APPROVE")
            self.assertEqual(r2["decision"], "HARD_BLOCK")
            self.assertGreaterEqual(r2["fused_risk_score"], 0.85)
            # Verify feedback loop persisted episodic lesson for USR-101
            lessons = orch.memory.get_recent_lessons("USR-101")
            self.assertEqual(len(lessons), 1)
            orch.memory.close()


if __name__ == "__main__":
    unittest.main()
