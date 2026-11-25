# Domain 01 — Hands-On Assessment Labs

Each lab uses the **Guided Assessment Kata** format:
- `CHALLENGE.md` — Problem brief, acceptance criteria, and stretch goals
- `starter/` — Pre-wired boilerplate with focused `# TODO (Obj X.Y)` blocks for **you** to implement
- `tests/test_lab.py` — Automated assessment suite (works with both `pytest` and `python3 -m unittest`)
- `solution/` — Complete reference implementation to compare against *after* you pass the tests

| Lab | Objectives | Focus |
| :--- | :---: | :--- |
| [lab-01-react-from-scratch](./lab-01-react-from-scratch/CHALLENGE.md) | `1.1`, `1.2`, `1.8` | Zero-framework ReAct agent on **NVIDIA NIM** with loop detection, structured error recovery, and KV-cache prefix ordering. |
| [lab-02-fraud-detection-mas](./lab-02-fraud-detection-mas/CHALLENGE.md) | `1.1`–`1.8` | **Complex Use Case:** 6-agent **Financial Fraud Detection** system with A2A envelopes, 2-hop Knowledge Graph, SQLite long-term memory, parallel fan-out, logic-tree routing, and Dynamic NIM Model Routing. |

---

## Quick Verification Commands

```bash
# 1. Grade your starter/ implementation (default target is `starter`):
python3 -m unittest discover -s 01-agent-architecture-and-design/hands-on/lab-01-react-from-scratch/tests -v
python3 -m unittest discover -s 01-agent-architecture-and-design/hands-on/lab-02-fraud-detection-mas/tests -v

# 2. Verify reference solution passes 100%:
LAB_TARGET=solution python3 -m unittest discover -s 01-agent-architecture-and-design/hands-on/lab-01-react-from-scratch/tests -v
LAB_TARGET=solution python3 -m unittest discover -s 01-agent-architecture-and-design/hands-on/lab-02-fraud-detection-mas/tests -v

# 3. Run live against NVIDIA NIM (once NVIDIA_API_KEY is in .env and `uv sync` is run):
uv run python 01-agent-architecture-and-design/hands-on/lab-01-react-from-scratch/starter/react_agent.py
uv run python 01-agent-architecture-and-design/hands-on/lab-02-fraud-detection-mas/starter/run_fraud_mas.py
```
