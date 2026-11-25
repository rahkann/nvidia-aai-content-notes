"""
Lab 01 (STARTER): Tamper-Evident Audit Log, Fairness Auditor & EU AI Act Classifier
===================================================================================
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

    def append(self, trace_id: str, actor: str, action: str, outcome: str) -> dict[str, Any]:
        """
        TODO (Objective 9.1):
        1. `prev_hash = self.entries[-1]["entry_hash"] if self.entries else self.GENESIS_HASH`
        2. Build `body = {"trace_id": trace_id, "actor": actor, "action": action, "outcome": outcome, "prev_hash": prev_hash}`
        3. Compute `entry_hash = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()`
        4. Append `{**body, "entry_hash": entry_hash}` to `self.entries` and return it.
        """
        raise NotImplementedError("Implement TamperEvidentAuditLog.append")

    def verify_integrity(self) -> bool:
        """
        TODO (Objective 9.1):
        Walk `self.entries` from index 0:
        - Verify `entry["prev_hash"] == expected_prev` (starting from `GENESIS_HASH`).
        - Recompute SHA-256 over the body fields (excluding `entry_hash`) and verify it equals `entry["entry_hash"]`.
        Return `True` only if every single entry passes; `False` if any entry was modified or deleted.
        """
        raise NotImplementedError("Implement TamperEvidentAuditLog.verify_integrity")


def check_counterfactual_fairness(
    decisions: list[tuple[str, bool]],
    max_gap: float = 0.05,
) -> dict[str, Any]:
    """
    TODO (Objective 9.3):
    `decisions` is a list of `(group_name, approved_bool)`.
    Compute approval rate per group, `parity_gap = max(rates) - min(rates)`,
    and return `{"passed": parity_gap <= max_gap + 1e-12, "parity_gap": round(parity_gap, 4), "group_rates": {g: round(r, 4)}}`.
    """
    raise NotImplementedError("Implement check_counterfactual_fairness")


def classify_eu_ai_act_tier(use_case: str) -> str:
    """
    TODO (Objective 9.5):
    Classify lowercase `use_case` keywords:
    - "social scoring" or "subliminal manipulation" -> "UNACCEPTABLE"
    - "medical" or "credit scoring" or "hiring" or "critical infrastructure" -> "HIGH_RISK"
    - "chatbot" or "deepfake" -> "LIMITED_RISK"
    - anything else -> "MINIMAL_RISK"
    """
    raise NotImplementedError("Implement classify_eu_ai_act_tier")
