# Challenge 02: Multi-Agent Financial Fraud Detection System

**Objectives Tested:** `1.1`–`1.8` (A2A Envelopes, Long-Term Memory, Parallel Multi-Agent Orchestration, Logic-Tree Decisioning, Knowledge Graph Traversal, Dynamic NIM Model Routing)

---

## Your Mission

You are building a 6-agent fraud investigation system inspired by *"Catch Me If You Can: A Multi-Agent Framework for Financial Fraud Detection"*. The mock data, SQLite schema, and NIM router boilerplate are pre-wired in `starter/`. Implement the **4 core architectural TODOs**:

1. **`starter/models.py` — A2A Loop Guard (`Obj 1.3`)**:
   - Implement `AgentMessage.validate_hop()` to raise `RuntimeError` if `self.hop_count > self.max_hops`.
2. **`starter/knowledge_graph.py` — Bounded $k$-Hop Relational Traversal (`Obj 1.7`)**:
   - Implement `FraudKnowledgeGraph.investigate_k_hops()` using BFS up to `max_hops`, skipping super-nodes whose degree exceeds `max_degree_guard`, and recording exact relational paths to any `flagged_fraud` users or `high_risk` merchants.
3. **`starter/memory.py` — User-Scoped Long-Term Episodic Memory (`Obj 1.4`)**:
   - Implement `get_recent_lessons(user_id, limit)` and `record_feedback(...)` ensuring strict `user_id` isolation (never leak another user's episodic memory!).
4. **`starter/run_fraud_mas.py` — Parallel Fan-Out & Logic-Tree Decisioning (`Obj 1.5`, `1.6`, `1.8`)**:
   - Implement `agent_decision_recommender()` (deterministic risk thresholds + VIP friction rule: scores `0.55..0.79` route VIPs to `MANUAL_REVIEW` instead of `SOFT_DECLINE_OTP`).
   - Wire parallel execution (`ThreadPoolExecutor`) of `PatternDivergenceAgent` and `GraphDetectiveAgent` inside `investigate()`, followed by Risk Synthesis (`deep` NIM tier) → Explanation (`fast` NIM tier) → Decision → Feedback Loop.

---

## How to Test Your Solution

```bash
# Run automated assessment tests against your starter/ implementation
LAB_TARGET=starter python3 -m unittest discover -s 01-agent-architecture-and-design/hands-on/lab-02-fraud-detection-mas/tests -v

# Or with pytest:
LAB_TARGET=starter uv run pytest 01-agent-architecture-and-design/hands-on/lab-02-fraud-detection-mas/tests -v

# Run your system end-to-end:
python3 01-agent-architecture-and-design/hands-on/lab-02-fraud-detection-mas/starter/run_fraud_mas.py --demo
uv run python 01-agent-architecture-and-design/hands-on/lab-02-fraud-detection-mas/starter/run_fraud_mas.py
```

*(Verify the test suite against the reference solution with `LAB_TARGET=solution`.)*

---

## Stretch Goals (After Passing All Tests)
1. **LangGraph Migration (`1.6`)**: Refactor `FraudDetectionOrchestrator` into a `langgraph.graph.StateGraph` with `SqliteSaver` checkpointing and an `interrupt_before=["feedback_loop"]` HITL pause.
2. **Adaptive Memory Recall (`1.4`)**: Run `TX-2002` a *second* time without deleting `fraud_memory.sqlite3` and update `DecisionRecommenderAgent` to automatically escalate if a prior `CONFIRMED_FRAUD_RING` lesson exists for that user.
3. **Live NVIDIA NIM**: Run without `--demo` using `NVIDIA_API_KEY` and compare latency between the `fast` (8B) and `deep` (Nemotron-70B) tiers.
