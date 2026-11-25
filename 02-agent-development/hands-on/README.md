# Domain 02 — Hands-On Assessment Labs

Each lab uses the **Guided Assessment Kata** format (`CHALLENGE.md` + `starter/` + `tests/test_lab.py` + `solution/`).

| Lab | Objectives | What You Build |
| :--- | :---: | :--- |
| [lab-01-resilient-tool-agent](./lab-01-resilient-tool-agent/CHALLENGE.md) | `2.3`, `2.4` | Production resilience layer for agent tools: **Transient vs. Permanent fault classification**, **Exponential Backoff + Full Jitter**, **3-State Circuit Breaker (`CLOSED/OPEN/HALF_OPEN`)**, **Idempotent Tool Execution**, and **Graceful Fallback**. |
| [lab-02-multimodal-streaming-agent](./lab-02-multimodal-streaming-agent/CHALLENGE.md) | `2.1`, `2.2`, `2.5`, `2.6` | **Complex Use Case:** Multimodal Describer Pipeline (Text + Chart/DePlot + Vision + Audio/Riva), Slot-Filling Dynamic Conversation Flow, Typed SSE Streaming (`status`/`token`/`done`) on **NVIDIA NIM**, Inline Feedback Binding, and a **Trajectory Evaluator**. |

---

## Quick Verification Commands

```bash
# Grade your starter/ implementations (default target is `starter`):
python3 -m unittest discover -s 02-agent-architecture-and-design/hands-on/lab-01-resilient-tool-agent/tests -v 2>/dev/null || \
python3 -m unittest discover -s 02-agent-development/hands-on/lab-01-resilient-tool-agent/tests -v
python3 -m unittest discover -s 02-agent-development/hands-on/lab-02-multimodal-streaming-agent/tests -v

# Verify reference solutions pass 100%:
LAB_TARGET=solution python3 -m unittest discover -s 02-agent-development/hands-on/lab-01-resilient-tool-agent/tests -v
LAB_TARGET=solution python3 -m unittest discover -s 02-agent-development/hands-on/lab-02-multimodal-streaming-agent/tests -v
```
