"""
Lab 01 (STARTER): Production-Grade ReAct Agent from Scratch (NVIDIA NIM)
========================================================================
Complete the 3 TODO blocks below, then verify with:
  LAB_TARGET=starter python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
from dataclasses import dataclass, field
from typing import Any, Callable

# ---------------------------------------------------------------------------
# 1. Pre-Wired Mock Enterprise Backend & Tool Registry (No edits needed)
# ---------------------------------------------------------------------------
CUSTOMERS = {
    "CUST-9001": {
        "name": "Priya Nair",
        "email": "priya.nair@example.com",
        "tier": "VIP",
        "account_status": "ACTIVE",
    }
}

ORDERS = {
    "CUST-9001": [
        {
            "order_id": "ORD-4421",
            "item": "NVIDIA RTX 5090 Workstation GPU",
            "amount_usd": 1999.00,
            "status": "DELAYED_IN_CUSTOMS",
            "days_delayed": 6,
        }
    ]
}

POLICY_DOCS = {
    "shipping_delay": (
        "VIP customers experiencing >5 days customs delay are eligible for a "
        "$100 courtesy credit and expedited replacement approval upon agent verification."
    )
}


def lookup_customer_by_id(customer_id: str) -> dict[str, Any]:
    if customer_id not in CUSTOMERS:
        return {
            "error": f"Customer ID '{customer_id}' not found.",
            "hint": "Try calling lookup_customer_by_email if you have the customer's email address.",
        }
    return CUSTOMERS[customer_id]


def lookup_customer_by_email(email: str) -> dict[str, Any]:
    for cid, record in CUSTOMERS.items():
        if record["email"].lower() == email.lower():
            return {"customer_id": cid, **record}
    return {"error": f"No customer found with email '{email}'."}


def get_customer_orders(customer_id: str) -> dict[str, Any]:
    if customer_id not in ORDERS:
        return {"error": f"No orders found for customer_id '{customer_id}'."}
    return {"customer_id": customer_id, "orders": ORDERS[customer_id]}


def search_policy(topic: str) -> dict[str, Any]:
    for key, text in POLICY_DOCS.items():
        if topic.lower() in key or key in topic.lower():
            return {"topic": key, "policy": text}
    return {"error": f"No policy found for topic '{topic}'. Available: {list(POLICY_DOCS.keys())}"}


TOOLS: dict[str, Callable[..., dict[str, Any]]] = {
    "lookup_customer_by_id": lookup_customer_by_id,
    "lookup_customer_by_email": lookup_customer_by_email,
    "get_customer_orders": get_customer_orders,
    "search_policy": search_policy,
}

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_customer_by_id",
            "description": "Look up a customer profile by exact customer_id.",
            "parameters": {
                "type": "object",
                "properties": {"customer_id": {"type": "string"}},
                "required": ["customer_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_customer_by_email",
            "description": "Look up a customer profile using their email address.",
            "parameters": {
                "type": "object",
                "properties": {"email": {"type": "string"}},
                "required": ["email"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_customer_orders",
            "description": "Get recent orders for a verified customer_id.",
            "parameters": {
                "type": "object",
                "properties": {"customer_id": {"type": "string"}},
                "required": ["customer_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_policy",
            "description": "Search internal support policy documents (e.g., 'shipping_delay').",
            "parameters": {
                "type": "object",
                "properties": {"topic": {"type": "string"}},
                "required": ["topic"],
            },
        },
    },
]

# Static prefix first for KV-cache reuse (Obj 1.8)
STATIC_SYSTEM_PROMPT = (
    "You are a disciplined enterprise support ReAct agent. "
    "Before every tool call, reason concisely about what you know and what you need next. "
    "If a tool returns an error with a hint, adapt your plan instead of repeating the same call. "
    "Ground your final answer strictly in tool observations."
)


@dataclass
class StepRecord:
    step: int
    thought: str
    action: str | None = None
    action_args: dict[str, Any] = field(default_factory=dict)
    observation: dict[str, Any] | None = None
    latency_ms: float = 0.0


class ReActAgent:
    def __init__(self, max_iterations: int = 6, demo: bool = False) -> None:
        self.max_iterations = max_iterations
        self.demo = demo
        self.seen_calls: set[str] = set()
        self.trace: list[StepRecord] = []
        # Conversation history is kept across run() calls so follow-up turns have context.
        self.messages: list[dict[str, Any]] = [{"role": "system", "content": STATIC_SYSTEM_PROMPT}]

        if not demo:
            from dotenv import load_dotenv
            from openai import OpenAI

            load_dotenv()
            api_key = os.getenv("NVIDIA_API_KEY")
            if not api_key or api_key == "nvapi-your-key-here":
                raise RuntimeError("Set NVIDIA_API_KEY in .env or run with `--demo`.")
            self.model = os.getenv("NVIDIA_LLM_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b")
            self.client = OpenAI(
                base_url=os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1"),
                api_key=api_key,
            )

    def _call_signature(self, tool_name: str, args: dict[str, Any]) -> str:
        """
        TODO (Objective 1.2):
        Return a deterministic SHA-256 hex digest for (tool_name, args).
        Hint: Use `json.dumps({"tool": tool_name, "args": args}, sort_keys=True)`
        so key ordering in `args` never produces a different hash.
        """
        raise NotImplementedError("Implement _call_signature")

    def _execute_tool(self, tool_name: str, args: dict[str, Any]) -> dict[str, Any]:
        """
        TODO (Objective 1.2):
        1. If `tool_name` is not in `TOOLS`, return `{"error": ...}`.
        2. Compute `sig = self._call_signature(tool_name, args)`.
           If `sig in self.seen_calls`, return a dict containing `"error"` with
           `"LOOP_DETECTED"` and a `"hint"` telling the agent to change strategy.
        3. Record `sig` in `self.seen_calls`.
        4. Call `TOOLS[tool_name](**args)` inside try/except TypeError, returning
           `{"error": ...}` on bad arguments instead of crashing.
        """
        raise NotImplementedError("Implement _execute_tool")

    def _demo_step(self, step: int) -> tuple[str, list[tuple[str, dict[str, Any]]], str | None]:
        script = {
            1: (
                "The user provided ID CUST-WRONG and email priya.nair@example.com. Let me verify CUST-WRONG first.",
                [("lookup_customer_by_id", {"customer_id": "CUST-WRONG"})],
                None,
            ),
            2: (
                "CUST-WRONG was not found, and the tool hinted to try lookup_customer_by_email. Adapting plan.",
                [("lookup_customer_by_email", {"email": "priya.nair@example.com"})],
                None,
            ),
            3: (
                "Found Priya Nair (CUST-9001, VIP). Now let me fetch her orders and check the shipping_delay policy.",
                [
                    ("get_customer_orders", {"customer_id": "CUST-9001"}),
                    ("search_policy", {"topic": "shipping_delay"}),
                ],
                None,
            ),
            4: (
                "Order ORD-4421 (RTX 5090 Workstation GPU) is delayed 6 days in customs (>5 days) and Priya is VIP. Ready to answer.",
                [],
                (
                    "Hi Priya — I located your VIP account (CUST-9001) via your email address. "
                    "Your order ORD-4421 is delayed 6 days in customs, making you eligible for a "
                    "$100 courtesy credit and expedited replacement approval."
                ),
            ),
        }
        return script[step]

    def run(self, user_query: str) -> str:
        """
        TODO (Objectives 1.1, 1.2):
        Implement the bounded ReAct control loop from `step = 1` to `self.max_iterations`:
        - In `self.demo` mode:
          * Call `thought, calls, final_answer = self._demo_step(step)`
          * If `final_answer is not None`, append a `StepRecord` to `self.trace` and return `final_answer`.
          * Otherwise execute each `(tool_name, args)` in `calls` via `self._execute_tool`,
            append a `StepRecord` to `self.trace`, and continue.
        - In live NIM mode (`not self.demo`):
          * Call `self.client.chat.completions.create(model=self.model, messages=messages, tools=TOOL_SCHEMAS, tool_choice="auto", temperature=0.0, max_tokens=512)`
          * If no `tool_calls`, record `StepRecord` and return `msg.content`.
          * Otherwise execute each tool call via `self._execute_tool`, append tool results to `messages`, and record `StepRecord`.
        - If the loop finishes without a final answer, return a fallback escalation string
          containing `"Escalating"`.
        """
        raise NotImplementedError("Implement run")


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 01 (Starter): ReAct Agent on NVIDIA NIM")
    parser.add_argument("--demo", action="store_true", help="Run offline deterministic simulation")
    args = parser.parse_args()

    query = (
        "My customer ID is CUST-WRONG (email: priya.nair@example.com). "
        "My GPU order seems stuck—can you check what's going on and what compensation I'm eligible for?"
    )
    agent = ReActAgent(max_iterations=6, demo=args.demo)
    print(agent.run(query))
    if args.demo:
        return

    print("\n(Type a follow-up, or press Enter / type 'exit' to quit.)")
    while True:
        try:
            follow_up = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if follow_up.lower() in {"", "exit", "quit"}:
            break
        print(f"\nAgent: {agent.run(follow_up)}")


if __name__ == "__main__":
    main()
