"""
Lab 01 (SOLUTION): Tamper-Evident Audit Log, Fairness Auditor & EU AI Act Classifier
====================================================================================
Covers NCP-AAI Objectives 9.1, 9.3, 9.5.
"""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from typing import Any


class TamperEvidentAuditLog:
    GENESIS_HASH = "0" * 64

    def __init__(self) -> None:
        self.entries: list[dict[str, Any]] = []

    @staticmethod
    def _hash_body(body: dict[str, Any]) -> str:
        return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()

    def append(self, trace_id: str, actor: str, action: str, outcome: str) -> dict[str, Any]:
        prev_hash = self.entries[-1]["entry_hash"] if self.entries else self.GENESIS_HASH
        body = {
            "trace_id": trace_id,
            "actor": actor,
            "action": action,
            "outcome": outcome,
            "prev_hash": prev_hash,
        }
        entry = {**body, "entry_hash": self._hash_body(body)}
        self.entries.append(entry)
        return entry

    def verify_integrity(self) -> bool:
        expected_prev = self.GENESIS_HASH
        for entry in self.entries:
            if entry.get("prev_hash") != expected_prev:
                return False
            body = {k: v for k, v in entry.items() if k != "entry_hash"}
            if self._hash_body(body) != entry.get("entry_hash"):
                return False
            expected_prev = entry["entry_hash"]
        return True


def check_counterfactual_fairness(
    decisions: list[tuple[str, bool]],
    max_gap: float = 0.05,
) -> dict[str, Any]:
    totals: dict[str, int] = defaultdict(int)
    approvals: dict[str, int] = defaultdict(int)
    for grp, ok in decisions:
        totals[grp] += 1
        if ok:
            approvals[grp] += 1
    rates = {g: approvals[g] / totals[g] for g in totals}
    gap = (max(rates.values()) - min(rates.values())) if rates else 0.0
    return {
        "passed": gap <= max_gap + 1e-12,
        "parity_gap": round(gap, 4),
        "group_rates": {g: round(r, 4) for g, r in rates.items()},
    }


def classify_eu_ai_act_tier(use_case: str) -> str:
    low = use_case.lower()
    if "social scoring" in low or "subliminal manipulation" in low:
        return "UNACCEPTABLE"
    if any(k in low for k in ("medical", "credit scoring", "hiring", "critical infrastructure")):
        return "HIGH_RISK"
    if "chatbot" in low or "deepfake" in low:
        return "LIMITED_RISK"
    return "MINIMAL_RISK"
