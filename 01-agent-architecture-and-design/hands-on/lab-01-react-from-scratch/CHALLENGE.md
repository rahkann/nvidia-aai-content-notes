# Challenge 01: Production-Grade ReAct Agent from Scratch (NVIDIA NIM)

**Objectives Tested:** `1.1` (Transparent UI/Trace), `1.2` (ReAct Reasoning & Action Framework), `1.8` (KV-Cache Prefix Optimization)

---

## Your Mission

Implement the core reliability and execution logic inside `starter/react_agent.py` so a ReAct support agent can:
1. **Hash & detect duplicate tool calls** (`_call_signature` + `_execute_tool`) so a confused LLM can never trap itself in an infinite loop calling the same failing tool with identical arguments.
2. **Return structured, actionable error observations** when an unknown tool is requested, invalid arguments are passed, or a duplicate call is detected (never crash the loop!).
3. **Execute the bounded ReAct loop** (`run`) respecting `max_iterations`, tracking every step in `self.trace`, and gracefully escalating if the iteration budget is exhausted.

---

## How to Test Your Solution

```bash
# Run automated assessment tests against your starter/ implementation
LAB_TARGET=starter python3 -m unittest discover -s 01-agent-architecture-and-design/hands-on/lab-01-react-from-scratch/tests -v

# Or with pytest (after `uv sync --extra dev`):
LAB_TARGET=starter uv run pytest 01-agent-architecture-and-design/hands-on/lab-01-react-from-scratch/tests -v

# Run your agent in demo mode or live NVIDIA NIM mode:
python3 01-agent-architecture-and-design/hands-on/lab-01-react-from-scratch/starter/react_agent.py --demo
uv run python 01-agent-architecture-and-design/hands-on/lab-01-react-from-scratch/starter/react_agent.py
```

*(To verify the test suite itself against the reference solution: run with `LAB_TARGET=solution`.)*

---

## Acceptance Criteria
- [ ] `_call_signature(tool_name, args)` produces identical SHA-256 hashes regardless of JSON key ordering (`{"a": 1, "b": 2}` == `{"b": 2, "a": 1}`).
- [ ] `_execute_tool` returns a dict containing `"error"` (and `"LOOP_DETECTED"`) if the exact same `(tool_name, args)` is called twice.
- [ ] `_execute_tool` catches `TypeError` on invalid arguments and returns `{"error": ...}` instead of raising.
- [ ] `run()` resolves the demo customer query in ≤ 4 steps, recovers from `CUST-WRONG` via `lookup_customer_by_email`, and populates `self.trace`.
- [ ] `run()` returns an escalation message if `max_iterations` is reached (e.g., `max_iterations=2`).

---

## Stretch Goals (After Passing All Tests)
1. **Live NIM Test**: Set `NVIDIA_API_KEY` in `.env` and run against `nvidia/llama-3.1-nemotron-70b-instruct`.
2. **Tool Timeout Guard**: Wrap tool execution with a timeout so a hung external API returns a structured timeout observation instead of blocking forever.
3. **Human Confirmation Gate (`1.1`)**: Add a `submit_replacement_order(order_id)` tool that pauses for explicit `y/n` user confirmation before executing.
