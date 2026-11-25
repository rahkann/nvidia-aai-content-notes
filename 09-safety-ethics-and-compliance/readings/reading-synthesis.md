# Domain 09 — Suggested Readings Synthesis

Source-by-source distilled takeaways from all 10 Suggested Readings in **Domain 09: Safety, Ethics, and Compliance (5% Exam Weight)**, mapped to objectives `9.1`–`9.5`.

---

## Readings 1–4: Securing GenAI With NVIDIA NIM & NeMo Guardrails (+ LangChain Templates)
- **Sources:**
  - [Securing GenAI Deployments with NVIDIA NIM & NeMo Guardrails](https://developer.nvidia.com/blog/securing-generative-ai-deployments-with-nvidia-nim-and-nvidia-nemo-guardrails/)
  - [Building Safer LLM Apps with LangChain Templates & NeMo Guardrails](https://developer.nvidia.com/blog/building-safer-llm-apps-with-langchain-templates-and-nvidia-nemo-guardrails/)
  - [NeMo Guardrails Developer & GitHub](https://github.com/NVIDIA/NeMo-Guardrails)
- **Maps to Objectives:** `9.1`, `9.2`, `9.3`, `9.4`
- **Key Takeaways**: Self-hosted NVIDIA NIM microservices (Llama 3.1 / Nemotron + NeMo Retriever) paired with **NeMo Guardrails** enforce topical boundaries, block unauthorized PII access/hacking attempts, moderate input/output toxicity, and integrate cleanly into LangChain/LangServe pipelines with low latency overhead.

---

## Readings 5–7: Regulatory & Ethical Frameworks (EU AI Act, FDA SaMD/PCCP, IEEE Ethically Aligned Design)
- **Sources:** [EU AI Act](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52021PC0206) · [FDA AI/ML SaMD](https://www.fda.gov/medical-devices/software-medical-device-samd/artificial-intelligence-and-machine-learning-software-medical-device) · [IEEE Ethically Aligned Design](https://ethicsinaction.ieee.org/)
- **Maps to Objectives:** `9.2`, `9.3`, `9.5`

### Key Regulatory Takeaways (Exam Must-Know!)
1. **EU AI Act (Horizontal Risk-Based Tiers)**:
   - **Unacceptable Risk** (*Prohibited*): Social scoring, cognitive manipulation of vulnerable groups.
   - **High-Risk** (*Strict Conformity Assessment, Risk Management, Audit Trails, Human Oversight*): Healthcare/SaMD, credit scoring, hiring, critical infrastructure, law enforcement.
   - **Limited Risk** (*Transparency Obligations*): Chatbots/deepfakes—must disclose AI interaction to users.
   - **Minimal Risk**: Spam filters, video games (voluntary codes).
2. **FDA Software as a Medical Device (SaMD) & PCCP**:
   - U.S. sectoral medical regulation (Class I/II/III).
   - **PCCP (Predetermined Change Control Plan)**: Allows ML/agentic medical software to pre-specify allowed post-market updates, validation protocols, and impact bounds during initial approval so safe iterative learning doesn't require a fresh clearance for every minor update.
3. **IEEE Ethically Aligned Design (EAD)**: Normative engineering principles prioritizing human well-being, accountability, transparency, and bias awareness *during* system design.

---

## Readings 8–10: Ragas Agentic Metrics, AI for Regulatory Compliance & Responsible AI Revisited
- **Sources:** [Ragas Agent Metrics](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/agents/) · [AI for Regulatory Compliance](https://www.leewayhertz.com/ai-for-regulatory-compliance/#core-technologies) · [Responsible AI Revisited](https://medium.com/@adnanmasood/responsible-ai-revisited-critical-changes-and-updates-since-our-2023-playbook-0c1610d57f37)
- **Maps to Objectives:** `9.1`, `9.3`, `9.4`, `9.5`
- **Key Takeaways**: Measure agent compliance quantitatively via **Ragas** (`ToolCallAccuracy`, `ToolCallF1`, `AgentGoalAccuracy`, `TopicAdherence`) alongside automated red-teaming, audit trails, and model/dataset license governance.
