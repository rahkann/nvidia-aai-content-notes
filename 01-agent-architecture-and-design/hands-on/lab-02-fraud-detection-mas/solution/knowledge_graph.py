"""
Lab 02 — Knowledge Graph for Multi-Hop Relational Fraud Reasoning
Covers Objective 1.7 (Knowledge Graphs for relational reasoning).

Demonstrates why a 2-hop graph traversal exposes a synthetic-identity fraud ring
that standard isolated transaction scoring or vector RAG would miss.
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
    """Lightweight adjacency-list Knowledge Graph (zero external deps required; mirrors Neo4j/cuGraph)."""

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
        # Users
        self.add_node("USR-101", "User", name="Alice Chen", flagged_fraud=False)
        self.add_node("USR-666", "User", name="Known Ring Mule", flagged_fraud=True)
        self.add_node("USR-202", "User", name="David Kim", flagged_fraud=False)

        # Devices
        self.add_node("DEV-991", "Device", fingerprint="fp_burner_android_01")
        self.add_node("DEV-202", "Device", fingerprint="fp_macbook_trusted")

        # Merchants & Addresses
        self.add_node("MER-SHELL", "Merchant", name="ShellElectro LLC", high_risk=True)
        self.add_node("MER-COFFEE", "Merchant", name="BlueBottle Coffee", high_risk=False)
        self.add_node("ADDR-404", "Address", street="404 Offshore PO Box")

        # Relationships (Alice appears clean, but shares DEV-991 with known fraudster USR-666!)
        self.add_edge("USR-101", "USES_DEVICE", "DEV-991")
        self.add_edge("USR-666", "USES_DEVICE", "DEV-991")
        self.add_edge("USR-666", "TRANSACTED_AT", "MER-SHELL")
        self.add_edge("MER-SHELL", "REGISTERED_AT", "ADDR-404")

        # David Kim's clean graph
        self.add_edge("USR-202", "USES_DEVICE", "DEV-202")
        self.add_edge("USR-202", "TRANSACTED_AT", "MER-COFFEE")

    def investigate_k_hops(
        self, start_nodes: list[str], max_hops: int = 2, max_degree_guard: int = 25
    ) -> GraphFinding:
        """Bounded BFS k-hop traversal with super-node degree guard (Obj 1.7)."""
        flagged_paths: list[str] = []
        linked_fraudsters: set[str] = set()
        high_risk_merchants: set[str] = set()

        for start in start_nodes:
            if start not in self.nodes:
                continue
            visited = {start}
            queue: deque[tuple[str, int, list[str]]] = deque([(start, 0, [start])])

            while queue:
                curr, depth, path = queue.popleft()
                if depth >= max_hops:
                    continue

                neighbors = self.adj.get(curr, [])
                if len(neighbors) > max_degree_guard:
                    # Super-node protection: skip overly dense hubs
                    continue

                for rel, nxt in neighbors:
                    if nxt in visited:
                        continue
                    visited.add(nxt)
                    new_path = path + [f"-[{rel}]->", nxt]
                    meta = self.nodes.get(nxt, {})

                    if meta.get("flagged_fraud"):
                        linked_fraudsters.add(nxt)
                        flagged_paths.append(" ".join(new_path))
                    if meta.get("high_risk"):
                        high_risk_merchants.add(nxt)
                        flagged_paths.append(" ".join(new_path))

                    queue.append((nxt, depth + 1, new_path))

        score = 0.0
        if linked_fraudsters:
            score += 0.65
        if high_risk_merchants:
            score += 0.25
        score = min(score, 1.0)

        if flagged_paths:
            summary = (
                f"Detected {len(linked_fraudsters)} linked fraudster(s) and "
                f"{len(high_risk_merchants)} high-risk merchant link(s) within {max_hops} hops."
            )
        else:
            summary = f"No fraud rings or high-risk entities found within {max_hops} hops."

        return GraphFinding(
            graph_risk_score=score,
            flagged_paths=flagged_paths,
            linked_fraudsters=sorted(linked_fraudsters),
            summary=summary,
        )
