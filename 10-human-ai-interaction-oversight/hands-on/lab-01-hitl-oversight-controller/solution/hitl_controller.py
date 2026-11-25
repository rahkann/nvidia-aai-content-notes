"""
Lab 01 (SOLUTION): HITL Oversight Controller & Automation-Bias Detector
=======================================================================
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
    if amount_usd > 10_000:
        return "HUMAN_ONLY_BLOCKED"
    if is_irreversible or amount_usd > 500 or confidence < 0.75:
        return "HITL_APPROVAL_REQUIRED"
    if amount_usd > 50:
        return "HOTL_AUDIT"
    return "AUTO_EXECUTE"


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
        decision: str,
        edited_args: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        cp = self.checkpoints[checkpoint_id]
        if decision == "APPROVE":
            final_args: dict[str, Any] | None = cp.proposed_args
            cp.status = "EXECUTED"
        elif decision == "EDIT_AND_APPROVE":
            final_args = edited_args if edited_args is not None else cp.proposed_args
            cp.status = "EXECUTED_WITH_EDIT"
            self.flywheel_pairs.append(
                {"trace_id": cp.trace_id, "rejected": cp.proposed_args, "chosen": final_args}
            )
        elif decision == "REJECT":
            final_args = None
            cp.status = "ABORTED"
        else:
            raise ValueError(f"Unsupported decision: {decision}")

        record = {
            "checkpoint_id": checkpoint_id,
            "trace_id": cp.trace_id,
            "reviewer_id": reviewer_id,
            "decision": decision,
            "status": cp.status,
            "final_args": final_args,
        }
        self.decision_log.append(record)
        return record


def detect_automation_bias(override_rate: float, known_model_error_rate: float) -> bool:
    return known_model_error_rate >= 0.08 and override_rate < known_model_error_rate * 0.25
