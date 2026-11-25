"""
Lab 01: Production-Grade ReAct Agent from Scratch (NVIDIA NIM)
==============================================================
Covers NCP-AAI Objectives:
  - 1.1: Transparent step-by-step UI/trace output
  - 1.2: ReAct (Reason + Act + Observe) with native JSON tool calling,
         loop detection, max-iteration budget, and structured error recovery
  - 1.8: KV-cache prefix-friendly prompt ordering & NIM OpenAI-compatible client

Run:
  python3 react_agent.py --demo         # Simulated LLM (no API key needed)
  uv run python react_agent.py          # Live NVIDIA NIM (requires NVIDIA_API_KEY)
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
# 1. Mock Enterprise Backend & Tool Registry (with intentional error recovery)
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
    """Look up a customer record by exact customer_id (e.g., CUST-9001)."""
    if customer_id not in CUSTOMERS:
        # Structured, actionable error observation so the ReAct agent can self-correct!
        return {
            "error": f"Customer ID '{customer_id}' not found.",
            "hint": "Try calling lookup_customer_by_email if you have the customer's email address.",
        }
    return CUSTOMERS[customer_id]


def lookup_customer_by_email(email: str) -> dict[str, Any]:
    """Look up a customer record by email address."""
    for cid, record in CUSTOMERS.items():
        if record["email"].lower() == email.lower():
            return {"customer_id": cid, **record}
    return {"error": f"No customer found with email '{email}'."}


def get_customer_orders(customer_id: str) -> dict[str, Any]:
    """Retrieve recent orders for a verified customer_id."""
    if customer_id not in ORDERS:
        return {"error": f"No orders found for customer_id '{customer_id}'."}
    return {"customer_id": customer_id, "orders": ORDERS[customer_id]}


def search_policy(topic: str) -> dict[str, Any]:
    """Search internal customer-service policies by topic keyword."""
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

# OpenAI / NVIDIA NIM native tool schemas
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

# Static system prompt placed FIRST for TensorRT-LLM / NIM KV-cache prefix reuse (Obj 1.8)
STATIC_SYSTEM_PROMPT = (
    "You are a disciplined enterprise support ReAct agent. "
    "Before every tool call, reason concisely about what you know and what you need next. "
    "If a tool returns an error with a hint, adapt your plan instead of repeating the same call. "
    "Ground your final answer strictly in tool observations."
)


# ---------------------------------------------------------------------------
# 2. ReAct Execution Trace & Loop Guard
# ---------------------------------------------------------------------------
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
            try:
                from dotenv import load_dotenv
                from openai import OpenAI
            except ImportError as exc:
                raise RuntimeError(
                    "Install dependencies via `uv sync` or run with `--demo`."
                ) from exc

            load_dotenv()
            api_key = os.getenv("NVIDIA_API_KEY")
            if not api_key or api_key == "nvapi-your-key-here":
                raise RuntimeError(
                    "Set NVIDIA_API_KEY in .env (from build.nvidia.com) or run with `--demo`."
                )
            self.model = os.getenv("NVIDIA_LLM_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b")
            self.client = OpenAI(
                base_url=os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1"),
                api_key=api_key,
            )

    def _call_signature(self, tool_name: str, args: dict[str, Any]) -> str:
        payload = json.dumps({"tool": tool_name, "args": args}, sort_keys=True)
        return hashlib.sha256(payload.encode()).hexdigest()

    def _execute_tool(self, tool_name: str, args: dict[str, Any]) -> dict[str, Any]:
        if tool_name not in TOOLS:
            return {"error": f"Unknown tool '{tool_name}'. Available: {list(TOOLS.keys())}"}
        sig = self._call_signature(tool_name, args)
        if sig in self.seen_calls:
            return {
                "error": "LOOP_DETECTED: You already executed this exact tool call with identical arguments.",
                "hint": "Use a different tool/argument or synthesize your final answer now.",
            }
        self.seen_calls.add(sig)
        try:
            return TOOLS[tool_name](**args)
        except TypeError as exc:
            return {"error": f"Invalid arguments for '{tool_name}': {exc}"}

    def _demo_step(self, step: int) -> tuple[str, list[tuple[str, dict[str, Any]]], str | None]:
        """Deterministic scripted ReAct trace demonstrating error recovery."""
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
                    "Your order **ORD-4421** (NVIDIA RTX 5090 Workstation GPU, $1,999.00) has been delayed in customs for **6 days**. "
                    "Per our VIP shipping-delay policy (>5 days), you qualify for a **$100 courtesy credit** and **expedited replacement approval**. "
                    "Would you like me to submit the replacement request for your confirmation?"
                ),
            ),
        }
        return script[step]

    def run(self, user_query: str) -> str:
        messages = self.messages
        messages.append({"role": "user", "content": user_query})

        print("\n=== ReAct Agent Execution Trace ===")
        print(f"Mode : {'DEMO (offline simulation)' if self.demo else f'LIVE NVIDIA NIM ({self.model})'}")
        print(f"Query: {user_query}\n")

        for step in range(1, self.max_iterations + 1):
            t0 = time.perf_counter()

            if self.demo:
                thought, calls, final_answer = self._demo_step(step)
                latency_ms = (time.perf_counter() - t0) * 1000
                if final_answer is not None:
                    self.trace.append(StepRecord(step=step, thought=thought, latency_ms=latency_ms))
                    print(f"[Step {step}] Thought: {thought}")
                    print(f"\n=== Final Answer ===\n{final_answer}\n")
                    return final_answer
                for tool_name, args in calls:
                    obs = self._execute_tool(tool_name, args)
                    self.trace.append(
                        StepRecord(
                            step=step,
                            thought=thought,
                            action=tool_name,
                            action_args=args,
                            observation=obs,
                            latency_ms=latency_ms,
                        )
                    )
                    print(f"[Step {step}] Thought    : {thought}")
                    print(f"[Step {step}] Action     : {tool_name}({json.dumps(args)})")
                    print(f"[Step {step}] Observation: {json.dumps(obs)}\n")
                continue

            # Live NVIDIA NIM call with native tool calling
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=TOOL_SCHEMAS,
                tool_choice="auto",
                temperature=0.0,
                max_tokens=512,
            )
            latency_ms = (time.perf_counter() - t0) * 1000
            msg = resp.choices[0].message
            thought = (msg.content or "").strip()

            if not msg.tool_calls:
                self.trace.append(StepRecord(step=step, thought=thought, latency_ms=latency_ms))
                messages.append({"role": "assistant", "content": thought})
                print(f"[Step {step}] Final Answer ({latency_ms:.0f} ms):\n{thought}\n")
                return thought

            messages.append(msg.model_dump(exclude_none=True))
            for tc in msg.tool_calls:
                tool_name = tc.function.name
                try:
                    args = json.loads(tc.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}
                obs = self._execute_tool(tool_name, args)
                self.trace.append(
                    StepRecord(
                        step=step,
                        thought=thought,
                        action=tool_name,
                        action_args=args,
                        observation=obs,
                        latency_ms=latency_ms,
                    )
                )
                print(f"[Step {step}] Thought ({latency_ms:.0f} ms): {thought or '(direct tool call)'}")
                print(f"[Step {step}] Action     : {tool_name}({json.dumps(args)})")
                print(f"[Step {step}] Observation: {json.dumps(obs)}\n")
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "name": tool_name,
                        "content": json.dumps(obs),
                    }
                )

        fallback = "Escalating to human support: reached max_iterations without final resolution."
        print(f"\n[GUARDRAIL] {fallback}\n")
        return fallback


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 01: ReAct Agent on NVIDIA NIM")
    parser.add_argument("--demo", action="store_true", help="Run offline deterministic simulation")
    args = parser.parse_args()

    query = (
        "My customer ID is CUST-WRONG (email: priya.nair@example.com). "
        "My GPU order seems stuck—can you check what's going on and what compensation I'm eligible for?"
    )
    agent = ReActAgent(max_iterations=6, demo=args.demo)
    agent.run(query)
    if args.demo:
        return

    print("(Type a follow-up, or press Enter / type 'exit' to quit.)")
    while True:
        try:
            follow_up = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if follow_up.lower() in {"", "exit", "quit"}:
            break
        agent.run(follow_up)


if __name__ == "__main__":
    main()
