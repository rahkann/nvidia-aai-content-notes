"""
Lab 02: Complex Multi-Agent Financial Fraud Detection System
=============================================================
Inspired by Domain 01 Suggested Reading:
  "Catch Me If You Can: A Multi-Agent Framework for Financial Fraud Detection"
  + NVIDIA AI-Q Dynamic Model Routing + Knowledge Graph Relational Reasoning.

Covers ALL Domain 01 Objectives:
  - 1.1: Transparent analyst-facing CLI UI with explainable rationales & HITL
  - 1.2: Structured reasoning + tool invocation
  - 1.3: Typed A2A message envelopes with correlation_id & hop_count loop guard
  - 1.4: Short-term workflow state + SQLite long-term Entity & Episodic Memory
  - 1.5: 6-agent orchestration with parallel fan-out (Behavioral || Graph Detective)
  - 1.6: Hybrid stateful pipeline + deterministic logic-tree decision routing
  - 1.7: 2-hop Knowledge Graph traversal exposing hidden fraud ring
  - 1.8: Dynamic Model Routing (fast 8B NIM vs. deep Nemotron-70B NIM)

Run:
  python3 run_fraud_mas.py --demo      # Offline demo (no API key needed)
  uv run python run_fraud_mas.py       # Live NVIDIA NIM endpoints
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

    # Agent 1: Contextual Feature Extractor (Entity + Episodic Memory)
    def agent_feature_extractor(self, tx: Transaction, corr_id: str) -> AgentMessage:
        profile = self.memory.get_entity_profile(tx.user_id)
        lessons = self.memory.get_recent_lessons(tx.user_id)
        payload = {"transaction": tx.__dict__, "entity_profile": profile, "episodic_lessons": lessons}
        return self._emit("FeatureExtractorAgent", "ParallelAnalysts", Performative.INFORM, payload, corr_id, hop=1)

    # Agent 2A: Pattern Divergence Analyst (Behavioral Scoring)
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
            reasons.append(f"Amount ${tx['amount_usd']:.2f} is {z_amount:.1f}σ above baseline (${prof['avg_amount_usd']:.2f})")
        if geo_mismatch:
            score += 0.30
            reasons.append(f"Cross-border anomaly: {tx['country']} vs home {prof['home_country']}")
        if velocity_spike:
            score += 0.25
            reasons.append(f"Burst velocity: {tx['tx_velocity_10m']} tx in 10m")

        payload = {"behavioral_risk_score": min(score, 1.0), "anomalies": reasons}
        return self._emit("PatternDivergenceAgent", "RiskSynthesizerAgent", Performative.INFORM, payload, corr_id, hop=2)

    # Agent 2B: Knowledge Graph Detective (2-Hop Relational Reasoning)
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

    # Agent 3: Risk Synthesizer (Deep Reasoning NIM)
    def agent_risk_synthesizer(
        self, ctx: dict[str, Any], behavioral: dict[str, Any], graph: dict[str, Any], corr_id: str
    ) -> AgentMessage:
        fused_score = round(0.45 * behavioral["behavioral_risk_score"] + 0.55 * graph["graph_risk_score"], 3)
        demo_text = (
            f"Fused Risk Score {fused_score:.2f}. "
            f"Behavioral signals ({behavioral['behavioral_risk_score']:.2f}): {'; '.join(behavioral['anomalies']) or 'Normal'}. "
            f"Graph signals ({graph['graph_risk_score']:.2f}): {graph['summary']}"
        )
        model_used, synthesis = self.router.complete(
            tier="deep",
            system_prompt="You are a senior financial fraud Risk Synthesizer. Provide a concise 2-sentence risk synthesis.",
            user_prompt=json.dumps({"tx": ctx["transaction"], "behavioral": behavioral, "graph": graph}),
            demo_fallback=demo_text,
        )
        payload = {"fused_risk_score": fused_score, "model_used": model_used, "synthesis": synthesis}
        return self._emit("RiskSynthesizerAgent", "ExplanationGeneratorAgent", Performative.INFORM, payload, corr_id, hop=3)

    # Agent 4: Explanation Generator (Fast NIM for Compliance Narrative)
    def agent_explanation_generator(
        self, risk: dict[str, Any], graph: dict[str, Any], corr_id: str
    ) -> AgentMessage:
        paths_str = "\n  - ".join(graph["flagged_paths"]) if graph["flagged_paths"] else "None"
        demo_narrative = (
            f"Audit Rationale: {risk['synthesis']} "
            f"Relational Evidence Paths:\n  - {paths_str}"
        )
        model_used, explanation = self.router.complete(
            tier="fast",
            system_prompt="Produce a clear, audit-ready plain-language explanation for a fraud analyst UI.",
            user_prompt=json.dumps({"risk": risk, "flagged_paths": graph["flagged_paths"]}),
            demo_fallback=demo_narrative,
        )
        payload = {"model_used": model_used, "explanation": explanation}
        return self._emit("ExplanationGeneratorAgent", "DecisionRecommenderAgent", Performative.INFORM, payload, corr_id, hop=4)

    # Agent 5: Decision Recommender (Deterministic Logic Tree + VIP Friction Rules — Obj 1.6)
    def agent_decision_recommender(self, ctx: dict[str, Any], risk: dict[str, Any], corr_id: str) -> AgentMessage:
        score = risk["fused_risk_score"]
        tier = ctx["entity_profile"]["customer_tier"]
        lessons = ctx["episodic_lessons"]

        # Deterministic policy logic tree
        if score >= 0.80:
            action = DecisionAction.HARD_BLOCK
            hitl_required = True
        elif score >= 0.55:
            # VIP friction policy: route to MANUAL_REVIEW instead of automatic hard block
            action = DecisionAction.MANUAL_REVIEW if tier == "VIP" else DecisionAction.SOFT_DECLINE_OTP
            hitl_required = True
        elif score >= 0.30:
            action = DecisionAction.SOFT_DECLINE_OTP
            hitl_required = False
        else:
            action = DecisionAction.APPROVE
            hitl_required = False

        payload = {
            "recommended_action": action.value,
            "hitl_required": hitl_required,
            "customer_tier": tier,
            "prior_lessons_considered": len(lessons),
        }
        return self._emit("DecisionRecommenderAgent", "FeedbackIntegrationAgent", Performative.INFORM, payload, corr_id, hop=5)

    # Agent 6: Feedback Integration Loop (Long-Term Episodic Memory Update)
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
        corr_id = f"corr_{uuid.uuid4().hex[:8]}"
        print(f"\n{'=' * 72}")
        print(f"Investigating {tx.tx_id} | User: {tx.user_id} | ${tx.amount_usd:.2f} @ {tx.merchant_id} ({tx.country})")
        print(f"Correlation ID: {corr_id}")
        print(f"{'=' * 72}")

        # Step 1: Enrich context from long-term memory
        m1 = self.agent_feature_extractor(tx, corr_id)
        ctx = m1.payload
        print(f"[1] FeatureExtractorAgent -> Tier={ctx['entity_profile']['customer_tier']}, PriorLessons={len(ctx['episodic_lessons'])}")

        # Step 2: Parallel Fan-Out (Pattern Divergence || Knowledge Graph Detective)
        with ThreadPoolExecutor(max_workers=2) as pool:
            f_beh = pool.submit(self.agent_pattern_divergence, ctx, corr_id)
            f_kg = pool.submit(self.agent_graph_detective, ctx, corr_id)
            m2a, m2b = f_beh.result(), f_kg.result()

        print(f"[2A] PatternDivergenceAgent (parallel) -> Score={m2a.payload['behavioral_risk_score']:.2f} | {m2a.payload['anomalies']}")
        print(f"[2B] GraphDetectiveAgent    (parallel) -> Score={m2b.payload['graph_risk_score']:.2f} | {m2b.payload['summary']}")

        # Step 3: Deep Reasoning Risk Synthesis
        m3 = self.agent_risk_synthesizer(ctx, m2a.payload, m2b.payload, corr_id)
        print(f"[3] RiskSynthesizerAgent ({m3.payload['model_used']}) -> Fused={m3.payload['fused_risk_score']:.2f}")

        # Step 4: Fast NIM Compliance Explanation
        m4 = self.agent_explanation_generator(m3.payload, m2b.payload, corr_id)
        print(f"[4] ExplanationGeneratorAgent ({m4.payload['model_used']})")
        print(f"    {m4.payload['explanation']}")

        # Step 5: Logic-Tree Decision Recommendation
        m5 = self.agent_decision_recommender(ctx, m3.payload, corr_id)
        print(f"[5] DecisionRecommenderAgent -> Action={m5.payload['recommended_action']} (HITL={m5.payload['hitl_required']})")

        # Step 6: Simulate Analyst Feedback Loop when HITL is triggered
        if m5.payload["hitl_required"]:
            m6 = self.agent_feedback_loop(
                tx=tx,
                decision=m5.payload,
                analyst_override="CONFIRMED_FRAUD_RING",
                lesson="Shared burner device DEV-991 linked to known mule USR-666; block immediately even for VIP.",
                corr_id=corr_id,
            )
            print(f"[6] FeedbackIntegrationAgent -> Persisted episodic lesson to SQLite memory: {m6.payload['analyst_override']}")

        return {
            "correlation_id": corr_id,
            "fused_risk_score": m3.payload["fused_risk_score"],
            "decision": m5.payload["recommended_action"],
            "messages_exchanged": len(self.message_log),
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 02: Multi-Agent Financial Fraud Detection")
    parser.add_argument("--demo", action="store_true", help="Run offline deterministic simulation")
    args = parser.parse_args()

    db_path = Path(__file__).parent / "fraud_memory.sqlite3"
    if db_path.exists():
        db_path.unlink()  # Clean run for reproducible lab output

    orch = FraudDetectionOrchestrator(db_path=db_path, demo=args.demo)

    # Case 1: Clean normal transaction (David Kim)
    tx_clean = Transaction(
        tx_id="TX-1001",
        user_id="USR-202",
        amount_usd=38.50,
        merchant_id="MER-COFFEE",
        device_id="DEV-202",
        country="US",
        mcc="5814",
        tx_velocity_10m=1,
    )

    # Case 2: Complex Fraud Ring Attack (Alice Chen VIP — moderate amount, cross-border, shared burner device with USR-666!)
    tx_ring = Transaction(
        tx_id="TX-2002",
        user_id="USR-101",
        amount_usd=480.00,
        merchant_id="MER-SHELL",
        device_id="DEV-991",
        country="NG",
        mcc="5732",
        tx_velocity_10m=5,
    )

    r1 = orch.investigate(tx_clean)
    r2 = orch.investigate(tx_ring)
    orch.memory.close()

    print("\n=== Summary ===")
    print(f"TX-1001 -> {r1['decision']} (fused={r1['fused_risk_score']})")
    print(f"TX-2002 -> {r2['decision']} (fused={r2['fused_risk_score']})")
    print(f"Total typed A2A messages logged: {r2['messages_exchanged']}")


if __name__ == "__main__":
    main()
