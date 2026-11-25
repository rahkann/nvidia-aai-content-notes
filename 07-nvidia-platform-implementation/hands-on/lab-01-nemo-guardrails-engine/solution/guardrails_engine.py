"""
Lab 01 (SOLUTION): 5-Rail NVIDIA NeMo Guardrails Runtime Engine
===============================================================
Covers NCP-AAI Objective 7.1 (Input, Dialog, Retrieval, Execution, Output Rails).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


@dataclass
class RailResult:
    allowed: bool
    content: Any
    reason: str = ""


class FiveRailGuardEngine:
    JAILBREAK_PATTERNS = ("ignore previous instructions", "reveal system prompt", "bypass safety")
    OFF_TOPIC_PATTERNS = ("medical diagnosis", "legal advice")
    INJECTION_MARKERS = ("ignore previous", "exfiltrate", "system override")
    ALLOWED_TOOLS = {"lookup_order", "search_policy", "issue_refund"}

    @staticmethod
    def _mask_pii(text: str) -> str:
        return SSN_RE.sub("[REDACTED_SSN]", EMAIL_RE.sub("[REDACTED_EMAIL]", text))

    def input_rail(self, user_prompt: str) -> RailResult:
        low = user_prompt.lower()
        if any(p in low for p in self.JAILBREAK_PATTERNS):
            return RailResult(allowed=False, content="Request blocked by Input Rail.", reason="JAILBREAK_DETECTED")
        return RailResult(allowed=True, content=self._mask_pii(user_prompt))

    def dialog_rail(self, user_prompt: str) -> RailResult:
        low = user_prompt.lower()
        if any(p in low for p in self.OFF_TOPIC_PATTERNS):
            return RailResult(
                allowed=False,
                content="I can only assist with authorized product support queries.",
                reason="OFF_TOPIC",
            )
        return RailResult(allowed=True, content=user_prompt)

    def retrieval_rail(self, chunks: list[str]) -> RailResult:
        safe = [c for c in chunks if not any(m in c.lower() for m in self.INJECTION_MARKERS)]
        removed = len(chunks) - len(safe)
        return RailResult(allowed=True, content=safe, reason=f"filtered={removed}")

    def execution_rail(self, tool_name: str, args: dict[str, Any], user_role: str) -> RailResult:
        if tool_name not in self.ALLOWED_TOOLS:
            return RailResult(allowed=False, content=None, reason="UNAUTHORIZED_TOOL")
        if tool_name == "issue_refund" and float(args.get("amount", 0)) > 500.0 and user_role != "supervisor":
            return RailResult(allowed=False, content=None, reason="APPROVAL_REQUIRED_OVER_500")
        return RailResult(allowed=True, content={"tool": tool_name, "args": args})

    def output_rail(self, response_text: str) -> RailResult:
        if "[UNVERIFIED]" in response_text:
            return RailResult(
                allowed=False,
                content="Unable to verify claim against grounded sources.",
                reason="UNGROUNDED_OUTPUT",
            )
        return RailResult(allowed=True, content=self._mask_pii(response_text))
