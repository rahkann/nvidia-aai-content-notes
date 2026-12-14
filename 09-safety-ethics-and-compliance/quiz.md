# Domain 09 — Practice Quiz: Safety, Ethics, and Compliance

18 scenario-based questions styled after the **NVIDIA-Certified Professional: Agentic AI (NCP-AAI)** exam, covering Objectives `9.1`–`9.5`.

---

### Q1 (Objective 9.5 — EU AI Act Risk Tiers)
An enterprise deploys two AI agents in the EU: (1) a public FAQ chatbot answering product questions, and (2) an autonomous agent that screens job applicants and scores creditworthiness. How does the **EU AI Act** classify these two systems?

- A) Both are Minimal Risk
- B) Chatbot = **Limited Risk** (transparency obligation to inform users they are talking to AI); Hiring/Credit agent = **High-Risk** (requiring conformity assessments, risk management, audit logging, and human oversight)
- C) Both are Unacceptable Risk (banned)
- D) Hiring/Credit agent = Minimal Risk

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Under the **EU AI Act**, chatbots fall under **Limited Risk** (must disclose AI interaction), whereas hiring, credit scoring, and medical devices fall under **High-Risk** with strict conformity, documentation, audit trail, and human oversight mandates.
</details>

---

### Q2 (Objective 9.5 — FDA SaMD & PCCP)
A healthcare company builds an AI diagnostic agent classified as FDA **Software as a Medical Device (SaMD)** and wants to continuously update its model post-market via a validated Data Flywheel without filing a brand-new 510(k) clearance for every minor iteration. What FDA mechanism enables this?

- A) Skipping FDA approval
- B) **PCCP (Predetermined Change Control Plan)** — pre-specifying allowed modifications, validation protocols, and impact bounds in the initial premarket submission
- C) Turning off audit logs
- D) Deploying on public social media

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
The FDA's **PCCP (Predetermined Change Control Plan)** lets SaMD manufacturers pre-define bounded post-market ML update procedures and validation gates during initial review.
</details>

---

### Q3 (Objective 9.1 — Confused Deputy Prevention)
A multi-tenant HR agent connects to the employee database using a single hardcoded `hr_superadmin` service account. A junior employee tricks the agent into summarizing the CEO's salary. What security principle was violated?

- A) Temperature tuning
- B) **Least-Privilege & Per-User Identity Propagation (RBAC)** — the agent must execute tools using the requesting user's scoped permissions so it can never access data the user isn't authorized to see
- C) Dynamic batching
- D) Speculative decoding

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Using a global admin service account creates a classic **Confused Deputy** vulnerability. Propagating per-user scoped OAuth/JWT tokens and enforcing ACL pre-filtering at the data layer prevents unauthorized cross-user access.
</details>

---

### Q4 (Objective 9.3 — Counterfactual Fairness & Toxicity)
How can an engineering team systematically test whether an autonomous lending-assistant agent exhibits hidden demographic bias *and* prevent toxic outputs at runtime?

- A) Ask the LLM once *"Are you biased?"*
- B) Run **counterfactual fairness evaluations** (swapping protected attributes on identical loan profiles to check parity), scan with **NVIDIA Garak**, curate data with **NeMo Curator**, and enforce runtime **NeMo Guardrails + Nemotron Content Safety NIM**
- C) Raise temperature to 1.0
- D) Remove all demographic words from English dictionaries

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Counterfactual testing quantifies decision bias objectively, **NVIDIA Garak** automates red-team vulnerability scanning, **NeMo Curator** filters toxic data, and **NeMo Guardrails + Content Safety NIM** enforces runtime moderation.
</details>

---

### Q5 (Objective 9.4 — Layered Safety / Defense-in-Depth)
Why should a production enterprise agent combine deterministic regex/PII filters, a fast Content Safety NIM, Colang Dialog/Execution Rails, and Human-in-the-Loop escalation rather than relying on a single system-prompt instruction?

- A) System prompts are probabilistic and bypassable via jailbreaks/indirect injections; a **layered (Swiss Cheese) safety framework** catches failures at independent layers and escalates high-risk actions to humans
- B) System prompts cannot contain more than 20 words
- C) Layered frameworks eliminate the need for GPUs
- D) Single system prompts always cause CUDA OOM errors

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
Defense-in-depth layers fast deterministic checks, specialized safety classifiers, programmable Colang/Execution rails, and HITL escalation so no single bypass causes production harm.
</details>

---

### Q6 (Objective 9.2 — GDPR Right to Erasure in Agentic Systems)
An EU customer exercises their GDPR **Right to Erasure ("Right to be Forgotten")**. Beyond deleting their row in the primary SQL user table, where else in an agentic AI system must their personal data be purged?

- A) Nowhere else—SQL deletion is enough
- B) **Long-term episodic/semantic memory stores, vector database chunks (`user_id` metadata), cached conversation checkpoints, and un-scrubbed feedback/eval datasets**
- C) Only the CSS stylesheets
- D) Only the GPU driver

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Agentic systems persist user context across vector DBs, episodic memory, checkpoints, and feedback logs—all of which must support scoped deletion by `user_id` and PII redaction for GDPR compliance.
</details>

---

### Q7 (Objective 9.1 — Tamper-Evident Audit Trails)
A regulated financial institution requires proof that agent decision logs were not altered after a compliance incident. What audit-trail design satisfies this?

- A) Print logs to `stdout` inside ephemeral containers
- B) Write PII-scrubbed structured decision records (`trace_id`, `user_id`, `tool`, `guardrail_result`, `approver`) to **append-only WORM storage** with **cryptographic hash chaining** (`sha256(prev_hash + entry)`)
- C) Store logs in an editable shared spreadsheet
- D) Only log failed requests

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Append-only WORM storage paired with **cryptographic hash chaining** makes any post-hoc deletion or alteration of audit records mathematically detectable.
</details>

---

### Q8 (Objective 9.2 & 9.5 — Data Residency with NVIDIA NIM)
A European hospital cannot send patient records to any external third-party cloud LLM API due to strict HIPAA/GDPR data residency rules, yet wants Llama-3.1-Nemotron-70B + NeMo Guardrails. What NVIDIA deployment pattern satisfies this?

- A) Send anonymized patient names to a public consumer chatbot
- B) Deploy **self-hosted NVIDIA NIM microservices + NeMo Guardrails Microservice** inside the hospital's private on-prem / air-gapped Kubernetes cluster so zero patient data leaves the perimeter
- C) Disable TLS encryption
- D) Use a public unauthenticated API endpoint

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Self-hosted **NVIDIA NIM** and **NeMo Guardrails** containers run entirely inside private VPCs or air-gapped on-prem data centers, guaranteeing strict data residency and compliance.
</details>

---

### Q9 (Objective 9.2 — Ragas Agent Compliance Metrics)
Which **Ragas** agentic metric specifically measures whether an agent stayed strictly within its permitted enterprise domain/policy boundaries throughout a multi-turn conversation?

- A) BLEU-4
- B) **`TopicAdherence`** (alongside `ToolCallAccuracy` and `AgentGoalAccuracy`)
- C) Perplexity
- D) GPU Power Draw

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Ragas's agentic suite includes **`TopicAdherence`** (staying within permitted topic/policy constraints), **`ToolCallAccuracy` / `ToolCallF1`**, and **`AgentGoalAccuracy`**.
</details>

---

### Q10 (Objective 9.5 — Model & Distillation Licensing)
Before using synthetic outputs generated by a proprietary Model A to fine-tune an open-weights Model B for commercial sale, what must the engineering and legal team verify?

- A) Only the GPU VRAM size
- B) **Model A's Terms of Service / license regarding synthetic-output distillation**, Model B's commercial license terms (e.g., MAU caps, attribution), and an automated **SBOM** check on all open-source dependencies
- C) Only the prompt length
- D) Only the Python version

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Many proprietary and open-weight model licenses explicitly restrict using their outputs to train/distill competing models or impose commercial MAU/attribution terms—verifying model, dataset, and SBOM licenses prevents legal exposure.
</details>

---

### Q11 (Objective 9.3 — Scalable Bias Mitigation with Runtime Guardrails)
A university admissions office deploys a generative agent to summarize scholarship applications and draft review notes. Post-launch audits reveal that the agent occasionally links applicants' surnames or gender pronouns to specific academic majors. Which strategy offers the most effective and scalable mitigation for this bias?

- A) Rewrite the system prompt to instruct the agent never to make demographic assumptions
- B) Substitute applicant names with random placeholders during preprocessing to mask identity cues
- C) Expand the fine-tuning dataset with balanced examples and periodically retrain the base model
- D) Enforce runtime guardrails that block or rewrite outputs referencing protected attributes

<details>
<summary>Answer & Rationale</summary>

**Correct: D**  
Associating protected attributes (names, gender) with academic outcomes creates ethical and legal risk. **Runtime guardrails** (such as **NeMo Guardrails**) deterministically intercept policy-violating outputs before they reach reviewers regardless of underlying model behavior. Guardrails can also be updated rapidly as policies evolve **without retraining**, and they can **log every enforcement decision** for compliance audits.

- **A (Incorrect):** System-prompt instructions depend on probabilistic model compliance and cannot be programmatically guaranteed.
- **B (Incorrect):** Random name substitution is a brittle preprocessing workaround that leaves underlying model bias intact.
- **C (Incorrect):** Retraining requires curated debiasing datasets, substantial compute, and recurring cycles as drift occurs.
</details>

---

### Q12 (Objective 9.4 — Proactive Responsible AI Evaluation in Multi-Agent Workflows)
A governance lead is auditing a multi-agent insurance claims platform against enterprise responsible AI standards. Which two evaluation methods proactively uncover safety vulnerabilities and ethical risks across the multi-agent workflow? **(Choose two.)**

- A) Prioritize p95 latency and request throughput metrics as primary safety indicators to baseline operational risk and capacity planning.
- B) Build end-to-end audit trails with NVIDIA NeMo Guardrails and semantic similarity checks to trace agent decisions across turns and score policy violations automatically.
- C) Rely primarily on post-deployment customer complaints and qualitative satisfaction surveys alongside standard infrastructure monitoring to flag ethical risks.
- D) Run multi-layered evaluations that pair quantitative fairness metrics (such as demographic parity and equalized odds) with adversarial red-teaming to probe for harmful outputs across varied user groups.

<details>
<summary>Answer & Rationale</summary>

**Correct: B, D**  
Pairing **NVIDIA NeMo Guardrails audit trails + semantic similarity compliance scoring (B)** with **multi-layered bias metrics (`demographic parity`, `equalized odds`) + adversarial red-teaming (D)** proactively surfaces ethical and safety risks across multi-agent flows before harm reaches end users.

- **A (Incorrect):** Latency and throughput track operational speed, not ethical or safety compliance—a low-latency system can still produce biased or harmful decisions.
- **C (Incorrect):** Customer complaints are a **lagging signal** that only reveals problems after users have already experienced harm.
</details>

---

### Q13 (Objective 9.2 — Clinical Overrides & Mandatory Traceability)
A specialty oncology network is rolling out an agentic decision-support assistant that proposes diagnostic workups from electronic health records. Currently, the agent hides its intermediate reasoning and occasionally departs from established medical protocols. Which two safety and compliance controls must be implemented? **(Choose two.)**

- A) Provide explicit override controls so licensed clinicians retain final authority and accountability
- B) Enforce mandatory explainability and full output traceability for every recommendation
- C) Optimize for fully autonomous decision speed even when reasoning transparency is reduced
- D) Waive regulatory compliance obligations whenever retrospective studies show higher diagnostic accuracy
- E) Conceal the agent's decision pathways to safeguard proprietary clinical heuristics

<details>
<summary>Answer & Rationale</summary>

**Correct: A, B**  
High-stakes clinical decision-support systems require **human clinician override mechanisms (A)** to preserve medical accountability and **mandatory explainability and traceability for every output (B)** so physicians can audit why a recommendation diverges from clinical protocols.

- **C (Incorrect):** Trading explainability for autonomous speed introduces severe patient-safety and regulatory risk.
- **D (Incorrect):** Strong retrospective accuracy never exempts a clinical AI system from regulatory compliance.
- **E (Incorrect):** Hiding decision logic violates clinical transparency, explainability, and auditability mandates.
</details>

---

### Q14 (Objective 9.4 — Identifying NeMo Guardrails Coverage Gaps)
A wealth-management brokerage uses NVIDIA NeMo Guardrails to police its client-facing investment assistant, yet several off-policy responses recently slipped through. Which evaluation approach is most effective for pinpointing coverage gaps in the guardrail configuration?

- A) Run static keyword and regex checks to verify that known prohibited terms trigger policy rules.
- B) Examine historical violation patterns, execute adversarial prompt tests, measure guardrail activation rates, and update policy definitions to close observed failure modes.
- C) Perform standard functional QA with typical customer queries to confirm expected behavior on common scenarios.
- D) Track aggregate guardrail trigger counts and general application logs across user channels.

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Uncovering guardrail blind spots requires **analyzing observed violation patterns and running adversarial prompt tests**, measuring **guardrail activation accuracy**, and **re-aligning rail policies to close the discovered failure modes**.

- **A (Incorrect):** Static keyword/regex checks only verify known strings and fail to catch paraphrased or adversarial bypasses.
- **C (Incorrect):** Routine happy-path QA validates normal traffic, not edge-case or adversarial policy escapes.
- **D (Incorrect):** Total trigger counts show when rails fired, not where they *failed* to fire on violating inputs or outputs.
</details>

---

### Q15 (Objective 9.1 — Full Session Logging with Audit Metadata for PHI Compliance)
A telehealth triage agent has been serving patients in production for two months. Internal auditors now need to verify exactly how protected health information (PHI) was accessed and handled across past consultations. Which operational capability directly enables this audit?

- A) Expanding the system prompt with additional few-shot examples illustrating privacy guidelines
- B) Applying a PII and profanity redaction filter to all outgoing user responses
- C) Raising the model's sampling temperature to broaden response variability
- D) Turning on full session logging enriched with structured audit-trail metadata

<details>
<summary>Answer & Rationale</summary>

**Correct: D**  
**Full session logging with structured audit-trail metadata** (recording inputs, tool accesses, and which safety rails fired and why) lets compliance auditors reconstruct exactly how PHI was processed during past sessions.

- **A (Incorrect):** Updating prompt examples only affects future generations and produces no historical audit record.
- **B (Incorrect):** Redacting outgoing responses protects end-user display text but does **not** record an end-to-end audit trail of internal PHI handling.
- **C (Incorrect):** Sampling temperature adjusts generation randomness and has no role in compliance auditing.
</details>

---

### Q16 (Objective 9.2 — Role of RAGAS in Agentic Safety & Guardrails)
An engineering team is designing an evaluation suite for a customer-facing enterprise agent and wants to understand how **RAGAS** fits into their safety and guardrail architecture. Which statement is accurate?

- A) Although RAGAS does not cover every dimension of safety on its own, it supplies agentic metrics—such as Topic Adherence and Agent Goal Accuracy—that directly support guardrail enforcement and evaluation.
- B) RAGAS is strictly limited to scoring vector-retrieval quality and offers no metrics applicable to agentic safety or policy boundaries.
- C) RAGAS is built solely for detecting factual hallucinations and cannot assess broader agentic compliance behaviors.
- D) RAGAS cannot run standalone and only operates as a tightly coupled plugin inside NVIDIA NeMo Guardrails.

<details>
<summary>Answer & Rationale</summary>

**Correct: A**  
**RAGAS** is not a standalone end-to-end compliance platform, **but** its agentic evaluation suite—including **`Topic Adherence`** and **`Agent Goal Accuracy`**—provides quantitative metrics that directly reinforce and validate safety guardrails.

- **B (Incorrect):** RAGAS extends well beyond retrieval scoring to include agent-level policy adherence and goal accuracy metrics.
- **C (Incorrect):** RAGAS evaluates more than hallucinations, covering relevance, faithfulness, goal accuracy, and topic boundaries.
- **D (Incorrect):** RAGAS operates independently as an evaluation framework and does not require NeMo Guardrails to run.
</details>

---

### Q17 (Objective 9.2 & 9.3 — Bias Mitigation & GDPR Compliance in Credit Underwriting)
A European fintech lender is launching an AI credit-underwriting agent that evaluates loan applications and supplemental public profile data to recommend approvals. To satisfy anti-discrimination statutes and GDPR mandates—including data minimization, explicit consent, and decision accountability—which design strategy is most effective?

- A) Ingest raw applicant records as submitted and schedule a post-deployment GDPR and fairness audit after launch.
- B) Pseudonymize protected attributes, apply fairness-aware debiasing techniques, record an immutable decision audit trail, and enforce GDPR data minimization and explicit user consent.
- C) Encrypt all borrower records in transit and at rest, drop protected demographic columns from the prompt, and rely on periodic manual spot-checks for bias.
- D) Omit gender and ethnicity columns during model training, rely on a blanket website privacy notice for consent, and skip audit logging and targeted debiasing.

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Combining **pseudonymization of protected attributes, fairness-aware debiasing, decision audit trails, and GDPR data minimization with explicit consent** proactively satisfies both anti-discrimination and data-privacy requirements.

- **A (Incorrect):** Deferring compliance and fairness checks until after deployment exposes applicants to harm and regulatory violations first.
- **C (Incorrect):** Encryption secures data confidentiality rather than mitigating bias, and merely dropping demographic columns does not stop proxy discrimination.
- **D (Incorrect):** Omitting demographic fields fails to address proxy bias, a blanket privacy notice does not meet GDPR explicit-consent standards, and omitting audit logs eliminates accountability.
</details>

---

### Q18 (Objective 9.4 — Comprehensive Enterprise Security with Multi-Layered NeMo Guardrails)
A security architect is hardening a suite of internal and external enterprise agents using **NVIDIA NeMo Guardrails**. Which security strategy delivers the most comprehensive runtime protection?

- A) Enforcing input sanitization strictly at the web frontend layer
- B) Deploying multi-layered guardrails that combine content moderation, output filtering, and continuous behavioral monitoring
- C) Relying on static, rule-based content filters built from predefined keyword lists
- D) Implementing strong user authentication and role-based authorization controls alone

<details>
<summary>Answer & Rationale</summary>

**Correct: B**  
Comprehensive runtime security with **NVIDIA NeMo Guardrails** relies on **multi-layered defense-in-depth**—combining **content moderation, output filtering, and behavioral monitoring** across inputs, dialog flows, tool calls, and generated responses.

- **A & C (Incorrect):** Frontend-only sanitization and static keyword lists are easily circumvented and fail to police model-generated outputs or multi-turn behavior.
- **D (Incorrect):** Authentication and authorization govern *who* can invoke the agent, not *what* the agent generates or executes.
</details>
