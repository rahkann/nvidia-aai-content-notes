"""
Lab 02 (STARTER) — Multi-Agent Financial Fraud Detection Orchestrator
Complete the 2 TODOs in `agent_decision_recommender` and `investigate`.
"""

from __future__ import annotations

import argparse
import json
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from knowledge_graph import FraudKnowledgeGraph
from llm_router import DynamicNIMRouter
from memory import FraudMemoryStore
from models import AgentMessage, DecisionAction, Performative, Transaction


class FraudDetectionOrchestrator:
    def __init__(self, db_path: Path, demo: bool = False) -> None:
        self.kg = FraudKnowledgeGraph()
        self.memory = FraudMemoryStore(db_path)
        self.router = DynamicNIMRouter(demo=demo)
        self.message_log: list[AgentMessage] = []

    def _emit(
        self, sender: str, recipient: str, intent: Performative, payload: dict[str, Any], corr_id: str, hop: int
    ) -> AgentMessage:
        msg = AgentMessage(
            sender=sender,
            recipient=recipient,
            intent=intent,
            payload=payload,
            correlation_id=corr_id,
            hop_count=hop,
        )
        msg.validate_hop()
        self.message_log.append(msg)
        return msg

    def agent_feature_extractor(self, tx: Transaction, corr_id: str) -> AgentMessage:
        profile = self.memory.get_entity_profile(tx.user_id)
        lessons = self.memory.get_recent_lessons(tx.user_id)
        payload = {"transaction": tx.__dict__, "entity_profile": profile, "episodic_lessons": lessons}
        return self._emit("FeatureExtractorAgent", "ParallelAnalysts", Performative.INFORM, payload, corr_id, hop=1)

    def agent_pattern_divergence(self, ctx: dict[str, Any], corr_id: str) -> AgentMessage:
        tx = ctx["transaction"]
        prof = ctx["entity_profile"]
        z_amount = (tx["amount_usd"] - prof["avg_amount_usd"]) / max(prof["std_amount_usd"], 1.0)
        geo_mismatch = tx["country"] != prof["home_country"]
        velocity_spike = tx["tx_velocity_10m"] > prof["typical_velocity_10m"] * 3

        score = 0.0
        reasons: list[str] = []
        if z_amount > 3.0:
            score += 0.45
            reasons.append(f"Amount ${tx['amount_usd']:.2f} is {z_amount:.1f}σ above baseline")
        if geo_mismatch:
            score += 0.30
            reasons.append(f"Cross-border anomaly: {tx['country']} vs home {prof['home_country']}")
        if velocity_spike:
            score += 0.25
            reasons.append(f"Burst velocity: {tx['tx_velocity_10m']} tx in 10m")

        payload = {"behavioral_risk_score": min(score, 1.0), "anomalies": reasons}
        return self._emit("PatternDivergenceAgent", "RiskSynthesizerAgent", Performative.INFORM, payload, corr_id, hop=2)

    def agent_graph_detective(self, ctx: dict[str, Any], corr_id: str) -> AgentMessage:
        tx = ctx["transaction"]
        finding = self.kg.investigate_k_hops(start_nodes=[tx["user_id"], tx["device_id"], tx["merchant_id"]], max_hops=2)
        payload = {
            "graph_risk_score": finding.graph_risk_score,
            "flagged_paths": finding.flagged_paths,
            "linked_fraudsters": finding.linked_fraudsters,
            "summary": finding.summary,
        }
        return self._emit("GraphDetectiveAgent", "RiskSynthesizerAgent", Performative.INFORM, payload, corr_id, hop=2)

    def agent_risk_synthesizer(
        self, ctx: dict[str, Any], behavioral: dict[str, Any], graph: dict[str, Any], corr_id: str
    ) -> AgentMessage:
        fused_score = round(0.45 * behavioral["behavioral_risk_score"] + 0.55 * graph["graph_risk_score"], 3)
        demo_text = f"Fused Risk Score {fused_score:.2f}. {graph['summary']}"
        model_used, synthesis = self.router.complete(
            tier="deep",
            system_prompt="You are a senior financial fraud Risk Synthesizer. Provide a concise 2-sentence risk synthesis.",
            user_prompt=json.dumps({"tx": ctx["transaction"], "behavioral": behavioral, "graph": graph}),
            demo_fallback=demo_text,
        )
        payload = {"fused_risk_score": fused_score, "model_used": model_used, "synthesis": synthesis}
        return self._emit("RiskSynthesizerAgent", "ExplanationGeneratorAgent", Performative.INFORM, payload, corr_id, hop=3)

    def agent_explanation_generator(
        self, risk: dict[str, Any], graph: dict[str, Any], corr_id: str
    ) -> AgentMessage:
        paths_str = "\n  - ".join(graph["flagged_paths"]) if graph["flagged_paths"] else "None"
        demo_narrative = f"Audit Rationale: {risk['synthesis']} Paths:\n  - {paths_str}"
        model_used, explanation = self.router.complete(
            tier="fast",
            system_prompt="Produce a clear, audit-ready plain-language explanation for a fraud analyst UI.",
            user_prompt=json.dumps({"risk": risk, "flagged_paths": graph["flagged_paths"]}),
            demo_fallback=demo_narrative,
        )
        payload = {"model_used": model_used, "explanation": explanation}
        return self._emit("ExplanationGeneratorAgent", "DecisionRecommenderAgent", Performative.INFORM, payload, corr_id, hop=4)

    def agent_decision_recommender(self, ctx: dict[str, Any], risk: dict[str, Any], corr_id: str) -> AgentMessage:
        """
        TODO (Objective 1.6 — Logic-Tree Decisioning):
        Implement deterministic policy routing using `score = risk["fused_risk_score"]`
        and `tier = ctx["entity_profile"]["customer_tier"]`:
        - score >= 0.80 -> HARD_BLOCK, hitl_required=True
        - 0.55 <= score < 0.80 -> MANUAL_REVIEW if tier == "VIP" else SOFT_DECLINE_OTP, hitl_required=True
        - 0.30 <= score < 0.55 -> SOFT_DECLINE_OTP, hitl_required=False
        - score < 0.30 -> APPROVE, hitl_required=False

        Emit via `self._emit("DecisionRecommenderAgent", "FeedbackIntegrationAgent", Performative.INFORM, payload, corr_id, hop=5)`
        where payload has `"recommended_action"` (action.value), `"hitl_required"`, `"customer_tier"`, `"prior_lessons_considered"`.
        """
        raise NotImplementedError("Implement agent_decision_recommender")

    def agent_feedback_loop(
        self, tx: Transaction, decision: dict[str, Any], analyst_override: str, lesson: str, corr_id: str
    ) -> AgentMessage:
        self.memory.record_feedback(
            tx_id=tx.tx_id,
            user_id=tx.user_id,
            agent_decision=decision["recommended_action"],
            analyst_override=analyst_override,
            lesson=lesson,
        )
        return self._emit(
            "FeedbackIntegrationAgent",
            "MemoryStore",
            Performative.FEEDBACK,
            {"stored": True, "analyst_override": analyst_override, "lesson": lesson},
            corr_id,
            hop=6,
        )

    def investigate(self, tx: Transaction) -> dict[str, Any]:
        """
        TODO (Objectives 1.5, 1.8 — Multi-Agent Orchestration & Parallel Fan-Out):
        1. Generate `corr_id = f"corr_{uuid.uuid4().hex[:8]}"`.
        2. Run `m1 = self.agent_feature_extractor(tx, corr_id)`.
        3. Use `ThreadPoolExecutor(max_workers=2)` to run `agent_pattern_divergence`
           and `agent_graph_detective` in parallel -> `m2a, m2b`.
        4. Run `m3 = self.agent_risk_synthesizer(m1.payload, m2a.payload, m2b.payload, corr_id)`.
        5. Run `m4 = self.agent_explanation_generator(m3.payload, m2b.payload, corr_id)`.
        6. Run `m5 = self.agent_decision_recommender(m1.payload, m3.payload, corr_id)`.
        7. If `m5.payload["hitl_required"]` is True, call `self.agent_feedback_loop(...)`.
        8. Return `{"correlation_id": corr_id, "fused_risk_score": m3.payload["fused_risk_score"],
                    "decision": m5.payload["recommended_action"], "messages_exchanged": len(self.message_log)}`.
        """
        raise NotImplementedError("Implement investigate")


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 02 (Starter): Multi-Agent Fraud Detection")
    parser.add_argument("--demo", action="store_true", help="Run offline deterministic simulation")
    args = parser.parse_args()

    db_path = Path(__file__).parent / "fraud_memory.sqlite3"
    if db_path.exists():
        db_path.unlink()

    orch = FraudDetectionOrchestrator(db_path=db_path, demo=args.demo)
    tx_ring = Transaction(
        tx_id="TX-2002", user_id="USR-101", amount_usd=480.00,
        merchant_id="MER-SHELL", device_id="DEV-991", country="NG", mcc="5732", tx_velocity_10m=5,
    )
    print(orch.investigate(tx_ring))
    orch.memory.close()


if __name__ == "__main__":
    main()
