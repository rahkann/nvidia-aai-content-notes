"""
Lab 01 (STARTER): HITL Oversight Controller & Automation-Bias Detector
======================================================================
Covers NCP-AAI Objectives 10.1, 10.2, 10.3, 10.4.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class PendingCheckpoint:
    checkpoint_id: str
    trace_id: str
    proposed_action: str
    proposed_args: dict[str, Any]
    rationale: str
    status: str = "PAUSED"


def route_autonomy_tier(amount_usd: float, confidence: float, is_irreversible: bool) -> str:
    """
    TODO (Objectives 10.1, 10.4):
    - If `amount_usd > 10000` -> `"HUMAN_ONLY_BLOCKED"`
    - Else if `is_irreversible` or `amount_usd > 500` or `confidence < 0.75` -> `"HITL_APPROVAL_REQUIRED"`
    - Else if `amount_usd > 50` -> `"HOTL_AUDIT"`
    - Else -> `"AUTO_EXECUTE"`
    """
    raise NotImplementedError("Implement route_autonomy_tier")


class HITLWorkflow:
    def __init__(self) -> None:
        self.checkpoints: dict[str, PendingCheckpoint] = {}
        self.flywheel_pairs: list[dict[str, Any]] = []
        self.decision_log: list[dict[str, Any]] = []

    def pause_for_review(self, cp: PendingCheckpoint) -> PendingCheckpoint:
        self.checkpoints[cp.checkpoint_id] = cp
        return cp

    def resolve_checkpoint(
        self,
        checkpoint_id: str,
        reviewer_id: str,
        decision: str,  # "APPROVE" | "EDIT_AND_APPROVE" | "REJECT"
        edited_args: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        TODO (Objectives 10.1, 10.2, 10.3):
        1. Look up `cp = self.checkpoints[checkpoint_id]` (raise KeyError if missing).
        2. If `decision == "APPROVE"`:
           `final_args = cp.proposed_args`, `cp.status = "EXECUTED"`
        3. If `decision == "EDIT_AND_APPROVE"`:
           `final_args = edited_args or cp.proposed_args`, `cp.status = "EXECUTED_WITH_EDIT"`
           Append `{"trace_id": cp.trace_id, "rejected": cp.proposed_args, "chosen": final_args}`
           to `self.flywheel_pairs`.
        4. If `decision == "REJECT"`:
           `final_args = None`, `cp.status = "ABORTED"`
        5. Else raise ValueError.
        6. Append immutable trace dict `{"checkpoint_id": checkpoint_id, "trace_id": cp.trace_id,
           "reviewer_id": reviewer_id, "decision": decision, "status": cp.status, "final_args": final_args}`
           to `self.decision_log` and return it.
        """
        raise NotImplementedError("Implement HITLWorkflow.resolve_checkpoint")


def detect_automation_bias(override_rate: float, known_model_error_rate: float) -> bool:
    """
    TODO (Objective 10.4):
    Return `True` if `known_model_error_rate >= 0.08` and `override_rate < known_model_error_rate * 0.25`.
    Otherwise return `False`.
    """
    raise NotImplementedError("Implement detect_automation_bias")
