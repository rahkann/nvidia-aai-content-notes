# Challenge 01: Tamper-Evident Audit Trail, Fairness Auditor & EU AI Act Classifier

**Objectives Tested:** `9.1` (Hash-Chained Audit Trails), `9.3` (Counterfactual Fairness), `9.5` (EU AI Act Risk Tiers)

---

## Your Mission

Complete the **3 governance TODOs** in `starter/compliance_engine.py`:
1. **`TamperEvidentAuditLog.append` & `verify_integrity` (`Obj 9.1`)**: Chain each record with `entry_hash = sha256(prev_hash + canonical_json(record))` so any post-hoc tampering is detected by `verify_integrity()`.
2. **`check_counterfactual_fairness` (`Obj 9.3`)**: Compute approval rate per demographic group, calculate `parity_gap = max_rate - min_rate`, and return `{"passed": parity_gap <= max_gap, "parity_gap": round(parity_gap, 4), "group_rates": ...}`.
3. **`classify_eu_ai_act_tier` (`Obj 9.5`)**: Classify use cases into `"UNACCEPTABLE"`, `"HIGH_RISK"`, `"LIMITED_RISK"`, or `"MINIMAL_RISK"`.

```bash
LAB_TARGET=starter python3 -m unittest discover -s 09-safety-ethics-and-compliance/hands-on/lab-01-audit-trail-and-fairness/tests -v
LAB_TARGET=solution python3 -m unittest discover -s 09-safety-ethics-and-compliance/hands-on/lab-01-audit-trail-and-fairness/tests -v
```
