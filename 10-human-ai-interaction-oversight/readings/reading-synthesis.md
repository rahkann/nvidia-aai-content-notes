# Domain 10 — Suggested Readings Synthesis

Source-by-source distilled takeaways from all 8 Suggested Readings in **Domain 10: Human-AI Interaction and Oversight (5% Exam Weight)**, mapped to objectives `10.1`–`10.4`.

---

## Readings 1–3: NVIDIA Agent Intelligence Toolkit, Data Flywheel Glossary & AI Code Generation
- **Sources:**
  - [NVIDIA Agent Intelligence / NeMo Agent Toolkit](https://developer.nvidia.com/agent-intelligence-toolkit)
  - [NVIDIA Data Flywheel Glossary](https://www.nvidia.com/en-us/glossary/data-flywheel/)
  - [Improve AI Code Generation Using NVIDIA Agent Intelligence Toolkit](https://developer.nvidia.com/blog/improve-ai-code-generation-using-nvidia-agent-intelligence-toolkit/)
- **Maps to Objectives:** `10.1`, `10.2`, `10.3`, `10.4`
- **Key Takeaways**:
  - **NVIDIA Data Flywheel**: Continuous closed loop capturing live interactions, human feedback, and exception logs → curating via NeMo Curator → tuning/distilling via NeMo Customizer/RL → evaluating via `nat eval` → deploying faster, cheaper, higher-accuracy NIMs.
  - **Interactive UI & Traceability**: NAT's built-in UI + Arize Phoenix/OpenTelemetry exporters surface step-by-step tool calls, reasoning traces, and latency spans for transparent human oversight.

---

## Readings 4–6: Human-in-the-Loop (HITL) AI & Agentic Systems
- **Sources:** [Medium — Cobus Greyling](https://cobusgreyling.medium.com/ai-agents-with-human-in-the-loop-f910d0c0384b) · [HolisticAI — HITL](https://www.holisticai.com/blog/human-in-the-loop-ai) · [OneReach.ai — HITL Agentic Systems](https://onereach.ai/blog/human-in-the-loop-agentic-ai-systems/)
- **Maps to Objectives:** `10.1`, `10.2`, `10.4`
- **Key Takeaways**:
  - **Bounded Autonomy**: Rather than forcing humans to approve every trivial step (alert fatigue!), route **only** high-risk, ambiguous, novel, or low-confidence actions to human reviewers.
  - **Escalation as a Safety Valve**: Predefined financial, operational, or uncertainty thresholds automatically pause execution and transfer rich context to human queues.
  - **Accountability & Anti-Automation Bias**: Humans must remain the ultimate accountable authority; UIs must present clear evidence and editable parameters so reviewers don't blindly rubber-stamp AI suggestions.

---

## Readings 7–8: Aporia AI Guardrails & Chain-of-Thought (CoT) Prompting
- **Sources:** [Aporia — AI Guardrails](https://www.aporia.com/learn/ai-guardrails/) · [Codecademy — CoT Prompting](https://www.codecademy.com/article/chain-of-thought-cot-prompting)
- **Maps to Objectives:** `10.3`, `10.4`
- **Key Takeaways**: Structured CoT reasoning summaries + real-time guardrails give human reviewers both **explainable decision traceability** and **hard intervention boundaries** before outputs or tool actions take effect.
