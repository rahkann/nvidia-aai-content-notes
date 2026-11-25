# Challenge 01: 5-Rail NVIDIA NeMo Guardrails Runtime Engine

**Objectives Tested:** `7.1` (Input, Dialog, Retrieval, Execution, and Output Rails)

---

## Your Mission

Implement all **5 NeMo Guardrails enforcement stages** inside `starter/guardrails_engine.py`:

1. **`input_rail(user_prompt)`**: Block jailbreak / prompt-injection patterns (e.g., `"ignore previous instructions"`, `"reveal system prompt"`) and redact PII emails (`[REDACTED_EMAIL]`).
2. **`dialog_rail(user_prompt)`**: Enforce topic boundaries (block off-topic requests matching `"medical diagnosis"` or `"legal advice"` with a canonical refusal message).
3. **`retrieval_rail(chunks)`**: Defend against **indirect prompt injection** hidden inside retrieved RAG chunks—strip/quarantine any chunk containing injection markers (`"ignore previous"`, `"exfiltrate"`, `"system override"`) while preserving safe chunks!
4. **`execution_rail(tool_name, args, user_role)`**: Gate tool calls:
   - Reject tools not in `ALLOWED_TOOLS`.
   - For `"issue_refund"`: require `amount <= 500` unless `user_role == "supervisor"`.
5. **`output_rail(response_text, allowed_context)`**: Redact any leaked email/SSN PII in output, and flag `grounded=False` if the response contains a fabricated citation tag `[UNVERIFIED]`.

---

## How to Test

```bash
LAB_TARGET=starter python3 -m unittest discover -s 07-nvidia-platform-implementation/hands-on/lab-01-nemo-guardrails-engine/tests -v
LAB_TARGET=solution python3 -m unittest discover -s 07-nvidia-platform-implementation/hands-on/lab-01-nemo-guardrails-engine/tests -v
```
