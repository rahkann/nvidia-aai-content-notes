# Domain 09 — Practice Quiz: Safety, Ethics, and Compliance

10 scenario-based questions styled after the **NVIDIA-Certified Professional: Agentic AI (NCP-AAI)** exam, covering Objectives `9.1`–`9.5`.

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
