"""
Lab 02 (STARTER) — Typed Agent-to-Agent (A2A) Envelopes
Complete TODO in `AgentMessage.validate_hop`.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class Performative(str, Enum):
    REQUEST = "REQUEST"
    INFORM = "INFORM"
    ESCALATE = "ESCALATE"
    FEEDBACK = "FEEDBACK"


class DecisionAction(str, Enum):
    APPROVE = "APPROVE"
    SOFT_DECLINE_OTP = "SOFT_DECLINE_OTP"
    MANUAL_REVIEW = "MANUAL_REVIEW"
    HARD_BLOCK = "HARD_BLOCK"


@dataclass
class Transaction:
    tx_id: str
    user_id: str
    amount_usd: float
    merchant_id: str
    device_id: str
    country: str
    mcc: str
    tx_velocity_10m: int
    customer_tier: str = "STANDARD"


@dataclass
class AgentMessage:
    sender: str
    recipient: str
    intent: Performative
    payload: dict[str, Any]
    correlation_id: str
    hop_count: int = 1
    max_hops: int = 10
    schema_version: str = "1.0"
    message_id: str = field(default_factory=lambda: f"msg_{uuid.uuid4().hex[:8]}")
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def validate_hop(self) -> None:
        """
        TODO (Objective 1.3):
        Raise a `RuntimeError` if `self.hop_count > self.max_hops` to prevent
        infinite agent-to-agent delegation loops.
        """
        raise NotImplementedError("Implement AgentMessage.validate_hop")
