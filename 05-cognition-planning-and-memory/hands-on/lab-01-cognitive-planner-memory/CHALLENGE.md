# Challenge 01: Cognitive Agent Engine (Time-Weighted Memory, DAG Planner & Grounded Reflexion)

**Objectives Tested:** `5.1` (Time-Weighted Memory & Conflict Resolution), `5.2`–`5.3` (Parallel DAG Planning), `5.4` (Checkpointed Stateful Execution), `5.5` (Grounded Reflexion Loop)

---

## Your Mission

Complete the **3 cognitive engine TODOs** in `starter/cognitive_engine.py`:

1. **`TimeWeightedMemory` (`Obj 5.1`)**:
   - `upsert_fact(fact_key, content, ...)`: If an active memory with the same `fact_key` already exists, mark the old one `superseded=True` before inserting the new one (conflict resolution!).
   - `retrieve(query_tokens, now_hours, top_k, ...)`: Filter out `superseded` memories, score active memories via:
     `score = w_rel * jaccard_sim + w_rec * math.exp(-decay_rate * max(0.0, now_hours - m.created_hour)) + w_imp * (m.importance / 10.0)`
     and return the top-`k` memories descending by score.
2. **`DAGPlanExecutor.execute` (`Obj 5.3`, `5.4`)**:
   - Accept a list of `PlanStep(step_id, depends_on, fn)` and an optional `checkpoint: dict[str, Any]` of already-completed step outputs (for crash/HITL resume!).
   - Execute ready waves in parallel (`ThreadPoolExecutor`), saving each completed step into `checkpoint` immediately after each wave.
   - If no step is ready while unfinished steps remain, raise `ValueError("Cyclic dependency detected in plan DAG")`.
3. **`run_grounded_reflexion` (`Obj 5.2`, `5.5`)**:
   - Run up to `max_attempts` iterations:
     - Call `candidate = actor_fn(task, reflections)`.
     - Call `passed, feedback = verifier_fn(candidate)` (external objective verifier!).
     - If `passed`: return `{"success": True, "output": candidate, "attempts": attempt, "reflections": reflections}`.
     - Else: append `feedback` to `reflections` and retry.
   - If budget exhausted, return `{"success": False, "output": candidate, "attempts": max_attempts, "reflections": reflections}`.

---

## How to Test

```bash
LAB_TARGET=starter python3 -m unittest discover -s 05-cognition-planning-and-memory/hands-on/lab-01-cognitive-planner-memory/tests -v
LAB_TARGET=solution python3 -m unittest discover -s 05-cognition-planning-and-memory/hands-on/lab-01-cognitive-planner-memory/tests -v
```
