# Capstone Project: Production-Grade NVIDIA Agentic AI System

An end-to-end multi-agent system tying together all 10 NCP-AAI exam domains:
- **Architecture (D1)**: Stateful LangGraph multi-agent orchestration + Knowledge Graph reasoning + A2A protocol
- **Development (D2)**: NVIDIA NIM (`llama-3.1-nemotron-70b-instruct`), custom tools, retry + circuit breaker, streaming
- **Evaluation & Tuning (D3)**: NeMo Agent Toolkit / Ragas eval harness + latency/accuracy tuning
- **Deployment & Scaling (D4)**: Containerized Docker/Kubernetes + Triton/TRT-LLM serving configs
- **Cognition & Memory (D5)**: Short-term episodic + long-term semantic memory + self-reflection planning
- **Knowledge & Data (D6)**: Hybrid RAG (Vector + BM25 + NIM Reranker) + structured SQL/API tools
- **NVIDIA Platform (D7)**: NIM microservices + NeMo Agent Toolkit + NeMo Guardrails
- **Run, Monitor, Maintain (D8)**: OpenTelemetry tracing, structured logs, drift & quality metrics
- **Safety & Compliance (D9)**: Layered NeMo Guardrails (Colang input/output/topic/PII rails) + audit trails
- **Human-AI Oversight (D10)**: Human-in-the-Loop approval gate, explainable traces, Data Flywheel feedback loop

*(To be built progressively or at the end after completing Domains 1–10.)*
