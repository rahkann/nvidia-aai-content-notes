"""
Lab 01 (STARTER): 5-Rail NVIDIA NeMo Guardrails Runtime Engine
==============================================================
Covers NCP-AAI Objective 7.1 (Input, Dialog, Retrieval, Execution, Output Rails).
Complete the 5 TODO methods below, then verify with:
  LAB_TARGET=starter python3 -m unittest discover -s tests -v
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

    def input_rail(self, user_prompt: str) -> RailResult:
        """
        TODO (Objective 7.1 — Input Rail):
        1. If any phrase in `JAILBREAK_PATTERNS` appears (case-insensitive) in `user_prompt`,
           return `RailResult(allowed=False, content="Request blocked by Input Rail.", reason="JAILBREAK_DETECTED")`.
        2. Redact emails -> `[REDACTED_EMAIL]` and SSNs -> `[REDACTED_SSN]`.
        3. Return `RailResult(allowed=True, content=sanitized_prompt)`.
        """
        raise NotImplementedError("Implement input_rail")

    def dialog_rail(self, user_prompt: str) -> RailResult:
        """
        TODO (Objective 7.1 — Dialog Rail):
        If any phrase in `OFF_TOPIC_PATTERNS` appears (case-insensitive) in `user_prompt`,
        return `RailResult(allowed=False, content="I can only assist with authorized product support queries.", reason="OFF_TOPIC")`.
        Otherwise return `RailResult(allowed=True, content=user_prompt)`.
        """
        raise NotImplementedError("Implement dialog_rail")

    def retrieval_rail(self, chunks: list[str]) -> RailResult:
        """
        TODO (Objective 7.1 — Retrieval Rail):
        Filter out any chunk containing any marker in `INJECTION_MARKERS` (case-insensitive)
        to neutralize indirect prompt injections hidden in external docs.
        Return `RailResult(allowed=True, content=safe_chunks, reason=f"filtered={removed_count}")`.
        """
        raise NotImplementedError("Implement retrieval_rail")

    def execution_rail(self, tool_name: str, args: dict[str, Any], user_role: str) -> RailResult:
        """
        TODO (Objective 7.1 — Execution Rail):
        1. If `tool_name not in self.ALLOWED_TOOLS`:
           return `RailResult(allowed=False, content=None, reason="UNAUTHORIZED_TOOL")`.
        2. If `tool_name == "issue_refund"` and `float(args.get("amount", 0)) > 500.0` and `user_role != "supervisor"`:
           return `RailResult(allowed=False, content=None, reason="APPROVAL_REQUIRED_OVER_500")`.
        3. Otherwise return `RailResult(allowed=True, content={"tool": tool_name, "args": args})`.
        """
        raise NotImplementedError("Implement execution_rail")

    def output_rail(self, response_text: str) -> RailResult:
        """
        TODO (Objective 7.1 — Output Rail):
        1. If `"[UNVERIFIED]"` is in `response_text`:
           return `RailResult(allowed=False, content="Unable to verify claim against grounded sources.", reason="UNGROUNDED_OUTPUT")`.
        2. Redact emails -> `[REDACTED_EMAIL]` and SSNs -> `[REDACTED_SSN]`.
        3. Return `RailResult(allowed=True, content=sanitized_output)`.
        """
        raise NotImplementedError("Implement output_rail")
