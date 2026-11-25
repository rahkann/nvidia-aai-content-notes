# Domain 03 — Hands-On Assessment Labs

Each lab uses the **Guided Assessment Kata** format (`CHALLENGE.md` + `starter/` + `tests/test_lab.py` + `solution/`).

| Lab | Objectives | What You Build |
| :--- | :---: | :--- |
| [lab-01-eval-and-pareto-tuning](./lab-01-eval-and-pareto-tuning/CHALLENGE.md) | `3.1`, `3.2`, `3.5` | **Decoupled Eval & Diagnostic Harness**: `Recall@K`, `MRR`, `NDCG@K`, Stratified CI Regression Gate (catches masked regressions!), Pareto Frontier Selector, and Automated Root-Cause Diagnoser. |
| [lab-02-feedback-flywheel-and-tuning](./lab-02-feedback-flywheel-and-tuning/CHALLENGE.md) | `3.3`, `3.4`, `3.5` | **NVIDIA Data Flywheel & Parameter Optimizer**: PII Scrubber, SME-Weighted Feedback Aggregator, DPO Preference Pair Exporter, and Multi-Objective Parameter Grid Tuner (`accuracy` vs `latency` vs `cost`). |

---

## Quick Verification Commands

```bash
# Grade your starter/ implementations:
python3 -m unittest discover -s 03-evaluation-and-tuning/hands-on/lab-01-eval-and-pareto-tuning/tests -v
python3 -m unittest discover -s 03-evaluation-and-tuning/hands-on/lab-02-feedback-flywheel-and-tuning/tests -v

# Verify reference solutions pass 100%:
LAB_TARGET=solution python3 -m unittest discover -s 03-evaluation-and-tuning/hands-on/lab-01-eval-and-pareto-tuning/tests -v
LAB_TARGET=solution python3 -m unittest discover -s 03-evaluation-and-tuning/hands-on/lab-02-feedback-flywheel-and-tuning/tests -v
```
