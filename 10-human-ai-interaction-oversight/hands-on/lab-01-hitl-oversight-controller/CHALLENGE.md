# Challenge 01: HITL Oversight Controller & Automation-Bias Detector

**Objectives Tested:** `10.1` (Selective HITL Escalation), `10.2` (Human-Edit Preference Delta), `10.3` (Explainable Decision Trace), `10.4` (Oversight & Automation-Bias Detection)

---

## Your Mission

Complete the **3 oversight TODOs** in `starter/hitl_controller.py`:
1. **`route_autonomy_tier(amount_usd, confidence, is_irreversible)` (`Obj 10.1`, `10.4`)**:
   - Return `"HUMAN_ONLY_BLOCKED"` if `amount_usd > 10000`
   - Return `"HITL_APPROVAL_REQUIRED"` if `is_irreversible` or `amount_usd > 500` or `confidence < 0.75`
   - Return `"HOTL_AUDIT"` if `amount_usd > 50`
   - Else return `"AUTO_EXECUTE"`
2. **`HITLWorkflow.resolve_checkpoint(checkpoint_id, reviewer_id, decision, edited_args)` (`Obj 10.1`, `10.2`, `10.3`)**:
   - Support `"APPROVE"`, `"EDIT_AND_APPROVE"`, and `"REJECT"`.
   - When `"EDIT_AND_APPROVE"`, record a `(rejected=original_args, chosen=edited_args)` preference pair in `self.flywheel_pairs` for the NVIDIA Data Flywheel!
3. **`detect_automation_bias(override_rate, known_model_error_rate)` (`Obj 10.4`)**:
   - Flag `True` if `known_model_error_rate >= 0.08` and `override_rate < known_model_error_rate * 0.25` (reviewers are rubber-stamping!).

```bash
LAB_TARGET=starter python3 -m unittest discover -s 10-human-ai-interaction-oversight/hands-on/lab-01-hitl-oversight-controller/tests -v
LAB_TARGET=solution python3 -m unittest discover -s 10-human-ai-interaction-oversight/hands-on/lab-01-hitl-oversight-controller/tests -v
```
