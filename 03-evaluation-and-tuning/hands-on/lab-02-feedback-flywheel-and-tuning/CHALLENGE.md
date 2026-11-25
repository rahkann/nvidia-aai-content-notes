# Challenge 02: NVIDIA Data Flywheel & Multi-Objective Parameter Tuner

**Objectives Tested:** `3.3` (Structured Feedback, PII Scrubbing, DPO Pair Export), `3.4` (Model & Routing Parameter Tuning), `3.5` (Failure-Mode Pareto Clustering)

---

## Your Mission

Implement the **3 core flywheel & tuning TODOs** in `starter/flywheel.py`:

1. **`scrub_pii` (`Obj 3.3`)**:
   - Mirror **NVIDIA NeMo Curator** privacy hygiene: redact email addresses → `[REDACTED_EMAIL]` and US SSNs (`123-45-6789`) → `[REDACTED_SSN]` before feedback enters eval/training pipelines.
2. **`FeedbackFlywheel.build_dpo_pairs` & `cluster_failures` (`Obj 3.3`, `3.5`)**:
   - Only export **verified preference pairs** `(prompt, chosen, rejected)` where `rating < 0`, `expected_output` is non-empty, and `reviewer_role == "domain_sme"` (preventing unvetted end-user feedback poisoning!), with PII scrubbed on all fields.
   - Cluster negative feedback by `category_tag` sorted by descending frequency to drive targeted optimization.
3. **`optimize_routing_threshold` (`Obj 3.4`)**:
   - Sweep candidate dynamic-routing thresholds `t in thresholds` (routing queries with `complexity >= t` to the 70B NIM, else fast 8B NIM) over a dataset of `QueryProfile` items.
   - Return the threshold that achieves **maximum accuracy** while staying within `max_avg_latency_ms` and `max_avg_cost` (breaking ties by lowest cost).

---

## How to Test

```bash
LAB_TARGET=starter python3 -m unittest discover -s 03-evaluation-and-tuning/hands-on/lab-02-feedback-flywheel-and-tuning/tests -v
LAB_TARGET=solution python3 -m unittest discover -s 03-evaluation-and-tuning/hands-on/lab-02-feedback-flywheel-and-tuning/tests -v
```
