# Challenge 01: Decoupled RAG/Agent Eval Harness & Root-Cause Diagnoser

**Objectives Tested:** `3.1` (IR & Eval Pipelines), `3.2` (Stratified Comparison & Pareto Selection), `3.5` (Root-Cause Diagnosis)

---

## Your Mission

Complete the **4 core evaluation TODOs** in `starter/eval_harness.py`:

1. **`recall_at_k`, `mrr`, `ndcg_at_k` (`Obj 3.1`)**:
   - Implement exact IR metrics used in NVIDIA DLI S-FX-32 (*Evaluating RAG and Semantic Search Systems*):
     - `recall_at_k(retrieved_ids, relevant_ids, k)`
     - `mrr(ranked_lists, relevant_sets)`
     - `ndcg_at_k(retrieved_ids, relevance_grades, k)` using $\text{DCG@K} = \sum_{i=1}^{K} \frac{2^{rel_i} - 1}{\log_2(i + 1)}$
2. **`check_stratified_regression_gate` (`Obj 3.2`)**:
   - Prevent **Simpson's Paradox** in CI! Even if overall mean accuracy improves, **block** the PR if *any* task category regresses more than `max_drop` below baseline.
3. **`select_pareto_optimal` (`Obj 3.2`)**:
   - Filter candidate agent configs that satisfy `p95_latency_ms <= max_latency_ms` and `cost_per_1k <= max_cost_per_1k`, then return the non-dominated Pareto-optimal configs sorted by highest `accuracy`.
4. **`diagnose_bottleneck` (`Obj 3.5`)**:
   - Inspect decoupled metrics (`recall_at_5`, `mrr`, `faithfulness`, `step_efficiency`, `tool_latency_share`) and return the **#1 targeted optimization bucket** (`"RETRIEVAL_RECALL"`, `"RETRIEVAL_RANKING"`, `"GENERATION_FAITHFULNESS"`, `"TOOL_EFFICIENCY"`, `"TOOL_LATENCY"`, or `"HEALTHY"`).

---

## How to Test

```bash
LAB_TARGET=starter python3 -m unittest discover -s 03-evaluation-and-tuning/hands-on/lab-01-eval-and-pareto-tuning/tests -v
LAB_TARGET=solution python3 -m unittest discover -s 03-evaluation-and-tuning/hands-on/lab-01-eval-and-pareto-tuning/tests -v
```
