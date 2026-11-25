# Domain 08 — Hands-On Assessment Lab

| Lab | Objectives | What You Build |
| :--- | :---: | :--- |
| [lab-01-drift-monitor-and-canary](./lab-01-drift-monitor-and-canary/CHALLENGE.md) | `8.1`–`8.5` | **Production Observability & SRE Controller**: Population Stability Index (PSI) Drift Detector, Automated Canary Rollback Gate, and TensorRT-LLM / DCGM Incident RCA Classifier. |

---

## Quick Verification Commands

```bash
# Grade your starter/ implementation:
python3 -m unittest discover -s 08-run-monitor-and-maintain/hands-on/lab-01-drift-monitor-and-canary/tests -v

# Verify reference solution passes 100%:
LAB_TARGET=solution python3 -m unittest discover -s 08-run-monitor-and-maintain/hands-on/lab-01-drift-monitor-and-canary/tests -v
```
