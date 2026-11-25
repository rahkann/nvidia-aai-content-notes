# Domain 10 — Practice Quiz: Human-AI Interaction and Oversight

8 scenario-based questions styled after the **NVIDIA-Certified Professional: Agentic AI (NCP-AAI)** exam, covering Objectives `10.1`–`10.4`.

---

### Q1 (Objective 10.1 — Preventing Automation Bias & Alert Fatigue)
An enterprise routes **100% of agent actions** (including trivial $2 shipping updates) to human supervisors for approval. Within two weeks, supervisors click "Approve" in <1 second without reading—missing a $45,000 erroneous wire transfer. What went wrong, and what is the fix?

- A) Supervisors need faster monitors
- B) **Alert fatigue induced automation bias**; implement **risk- and confidence-based selective escalation** (auto-execute low-risk routine actions under guardrails, and reserve synchronous HITL approval gates strictly for high-value, irreversible, or low-confidence actions)
- C) Remove human oversight completely
- D) Increase LLM temperature

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Flooding reviewers with trivial approvals causes alert fatigue and **automation bias** (blind rubber-stamping). Risk-tiered selective escalation keeps human attention sharp for genuinely high-stakes or ambiguous decisions.
</details>

---

### Q2 (Objective 10.1 & 10.4 — HITL vs. HOTL)
How does **Human-in-the-Loop (HITL)** differ from **Human-on-the-Loop (HOTL)** in agentic operations?

- A) **HITL** pauses execution synchronously for explicit human approval/edit before an action runs; **HOTL** allows autonomous execution within guardrails while humans monitor live dashboards and intervene asynchronously on anomalies
- B) They are identical
- C) HOTL bans all logging
- D) HITL is only used during pre-training

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
HITL provides synchronous pre-execution gating for high-stakes actions, whereas HOTL provides supervisory real-time monitoring and async intervention for high-volume lower-risk workflows.
</details>

---

### Q3 (Objective 10.2 — NVIDIA Data Flywheel & Preference Deltas)
In a customer-support copilot, human agents regularly edit the AI's drafted email replies before clicking Send. What is the highest-value way to feed these edits into an **NVIDIA Data Flywheel**?

- A) Discard the AI's original draft and only log the timestamp
- B) Capture the `(prompt, rejected=ai_draft, chosen=human_edit)` preference pair bound to `trace_id`, scrub PII via **NeMo Curator**, expand the golden eval set, and train via **NeMo Customizer (DPO/LoRA)** gated by `nat eval`
- C) Fine-tune immediately on un-scrubbed raw customer emails with zero evaluation
- D) Disable human editing

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
The delta between AI draft and human edit forms gold-standard `(chosen, rejected)` preference pairs—which, after PII scrubbing and CI evaluation gating, drive NVIDIA's Data Flywheel.
</details>

---

### Q4 (Objective 10.3 — Transparency Without Prompt Leakage)
An external banking customer asks why their credit-limit increase was escalated for review. Should the UI display the agent's raw internal Chain-of-Thought scratchpad containing system prompts and internal SQL table names?

- A) Yes, dump the raw prompt verbatim
- B) **No**—log the full raw trace securely in immutable audit storage for compliance/engineers, and surface a **sanitized, plain-language explanation with grounded policy citations** in the customer UI
- C) Refuse to give any explanation at all
- D) Show only a raw HTTP 200 status code

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Raw internal CoT leaks business logic and internal schemas. Best practice separates full auditable traces (for engineers/auditors) from clean, grounded, plain-language explanations (for end users and reviewers).
</details>

---

### Q5 (Objective 10.4 — Detecting Rubber-Stamping in Oversight Metrics)
Your HITL review queue has a **0.0% human override rate** across 5,000 consecutive high-risk agent recommendations, even though offline audits show the agent has a 12% error rate on that task slice. What does this signal?

- A) The agent suddenly became 100% accurate
- B) **Severe automation bias / rubber-stamping** by reviewers—recalibrate UI presentation (highlight uncertainty/evidence, require explicit checklist or editable fields, inject periodic gold-standard calibration checks)
- C) The database is too fast
- D) Guardrails are too strict

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
A 0% override rate when the underlying model has a known 12% error rate is a textbook indicator of **automation bias**—reviewers are rubber-stamping without inspecting evidence.
</details>

---

### Q6 (Objective 10.4 — Accountability & Audit Trails)
When a semi-autonomous agent approves an unauthorized discount due to a subtle prompt bug, who holds accountability and how is root cause proven?

- A) The LLM weights hold legal liability
- B) **Designated human/organizational owners** hold accountability, supported by an **immutable decision audit trail** recording `release_bundle_ver`, `trace_id`, retrieved context, guardrail outcome, and any human approver signature
- C) Nobody is accountable for probabilistic AI
- D) Delete the logs to avoid confusion

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Accountability always rests with designated human/organizational owners, backed by immutable decision traceability so incidents can be audited, corrected, and prevented from recurring.
</details>

---

### Q7 (Objective 10.1 — Editable HITL Controls)
A travel-booking agent proposes booking a $1,400 non-refundable flight, which triggers a HITL gate. Which UI design provides the best user-in-the-loop experience?

- A) A tiny popup with only an "OK" button
- B) A structured review card showing the proposed itinerary, price, cancellation policy, grounded search source, and **Approve / Edit Parameters / Reject** controls that resume or abort the checkpointed workflow
- C) Force the user to re-type the entire request from scratch
- D) Book the flight first and ask for approval tomorrow

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Structured review cards with grounded evidence and **Approve / Edit / Reject** actions before irreversible execution maximize user trust, accuracy, and speed.
</details>

---

### Q8 (Objective 10.3 & NVIDIA Stack — End-to-End Traceability)
Which combination of NVIDIA/ecosystem tools provides unified step-by-step decision traceability across multi-framework agents for human oversight and compliance audits?

- A) **NVIDIA NeMo Agent Toolkit (NAT)** OpenTelemetry instrumentation exporting full trace trees to **Arize Phoenix / LangSmith / Weave** paired with **NeMo Guardrails** decision logs
- B) `print()` statements to `/dev/null`
- C) Manual screenshots taken by users
- D) Disabling structured logging

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
NAT's built-in OpenTelemetry tracing + Phoenix/LangSmith exporters + NeMo Guardrails logs capture the full reproducible decision tree across every agent, tool, and policy check.
</details>
