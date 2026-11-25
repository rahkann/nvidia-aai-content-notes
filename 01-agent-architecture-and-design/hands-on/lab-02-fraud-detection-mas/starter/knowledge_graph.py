"""
Lab 02 (STARTER) — Knowledge Graph for Multi-Hop Relational Fraud Reasoning
Complete TODO in `FraudKnowledgeGraph.investigate_k_hops`.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any


@dataclass
class GraphFinding:
    graph_risk_score: float  # 0.0 - 1.0
    flagged_paths: list[str]
    linked_fraudsters: list[str]
    summary: str


class FraudKnowledgeGraph:
    def __init__(self) -> None:
        self.nodes: dict[str, dict[str, Any]] = {}
        self.adj: dict[str, list[tuple[str, str]]] = {}
        self._seed_enterprise_graph()

    def add_node(self, node_id: str, node_type: str, **attrs: Any) -> None:
        self.nodes[node_id] = {"type": node_type, **attrs}
        self.adj.setdefault(node_id, [])

    def add_edge(self, src: str, rel: str, dst: str) -> None:
        self.adj.setdefault(src, []).append((rel, dst))
        self.adj.setdefault(dst, []).append((f"REV_{rel}", src))

    def _seed_enterprise_graph(self) -> None:
        self.add_node("USR-101", "User", name="Alice Chen", flagged_fraud=False)
        self.add_node("USR-666", "User", name="Known Ring Mule", flagged_fraud=True)
        self.add_node("USR-202", "User", name="David Kim", flagged_fraud=False)

        self.add_node("DEV-991", "Device", fingerprint="fp_burner_android_01")
        self.add_node("DEV-202", "Device", fingerprint="fp_macbook_trusted")

        self.add_node("MER-SHELL", "Merchant", name="ShellElectro LLC", high_risk=True)
        self.add_node("MER-COFFEE", "Merchant", name="BlueBottle Coffee", high_risk=False)
        self.add_node("ADDR-404", "Address", street="404 Offshore PO Box")

        # Alice shares burner device DEV-991 with known fraudster USR-666 (2 hops away!)
        self.add_edge("USR-101", "USES_DEVICE", "DEV-991")
        self.add_edge("USR-666", "USES_DEVICE", "DEV-991")
        self.add_edge("USR-666", "TRANSACTED_AT", "MER-SHELL")
        self.add_edge("MER-SHELL", "REGISTERED_AT", "ADDR-404")

        self.add_edge("USR-202", "USES_DEVICE", "DEV-202")
        self.add_edge("USR-202", "TRANSACTED_AT", "MER-COFFEE")

    def investigate_k_hops(
        self, start_nodes: list[str], max_hops: int = 2, max_degree_guard: int = 25
    ) -> GraphFinding:
        """
        TODO (Objective 1.7):
        Perform a bounded BFS traversal up to `max_hops` from each node in `start_nodes`:
        1. Skip any node whose `len(self.adj.get(curr, [])) > max_degree_guard` (super-node guard!).
        2. Track path strings like `"USR-101 -[USES_DEVICE]-> DEV-991 -[REV_USES_DEVICE]-> USR-666"`.
        3. Whenever a reached neighbor has `flagged_fraud=True`, add it to `linked_fraudsters`
           and record the path in `flagged_paths`.
        4. Whenever a reached neighbor has `high_risk=True`, record it and its path in `flagged_paths`.
        5. Score: +0.65 if `linked_fraudsters` is non-empty, +0.25 if any high-risk merchant found (cap at 1.0).
        6. Return `GraphFinding(graph_risk_score, flagged_paths, sorted(linked_fraudsters), summary)`.
        """
        raise NotImplementedError("Implement FraudKnowledgeGraph.investigate_k_hops")
