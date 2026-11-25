"""
Lab 02 — Typed Agent-to-Agent (A2A) Communication Envelopes & Domain Models
Covers Objective 1.3 (structured A2A envelopes, correlation IDs, hop limits).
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
    """Versioned, traceable A2A message envelope with loop-prevention hop count."""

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
        if self.hop_count > self.max_hops:
            raise RuntimeError(
                f"A2A loop guard triggered: hop_count={self.hop_count} > max_hops={self.max_hops} "
                f"(correlation_id={self.correlation_id}, sender={self.sender})"
            )
