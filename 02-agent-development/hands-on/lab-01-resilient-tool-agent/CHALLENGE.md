# Challenge 01: Resilient & Idempotent Agent Tool Layer

**Objectives Tested:** `2.3` (Custom Tools & Idempotency), `2.4` (Transient Fault Handling, Exponential Backoff + Jitter, Circuit Breaker, Graceful Fallback)

---

## Your Mission

External APIs fail, throttle (`HTTP 429`), time out, and go down. Complete the **3 core resilience components** in `starter/resilience.py`:

1. **`CircuitBreaker` (`Obj 2.4`)**:
   - Implement the 3-state machine (`CLOSED` → `OPEN` → `HALF_OPEN`):
     - In `CLOSED`: execute `fn()`; reset `failure_count = 0` on success; increment `failure_count` on exception and trip to `OPEN` when `failure_count >= failure_threshold`.
     - In `OPEN`: if `now - opened_at < recovery_timeout`, fail fast by raising `CircuitOpenError`. Once cooldown expires, transition to `HALF_OPEN` and allow a probe call.
     - In `HALF_OPEN`: if the probe succeeds → reset to `CLOSED` (`failure_count = 0`); if it fails → immediately re-trip to `OPEN` with refreshed `opened_at`.
2. **`retry_with_backoff_jitter` (`Obj 2.4`)**:
   - Retry **only** `TransientFault` exceptions up to `max_retries` times.
   - Immediately re-raise `PermanentFault` (e.g., `400/403`) on attempt 1 with **zero retries**.
   - Compute full-jitter backoff delay: `random.uniform(0, min(max_delay, base_delay * (2 ** attempt)))` and pass it to `sleep_fn(delay)`.
3. **`IdempotentToolExecutor.execute_with_fallback` (`Obj 2.3`, `2.4`)**:
   - Check `self.idempotency_cache`: if `idempotency_key` already succeeded, return the cached result immediately without re-executing the side-effecting tool!
   - Otherwise execute `primary_fn` protected by `self.breaker` + `retry_with_backoff_jitter`.
   - If `CircuitOpenError` or `TransientFault` still bubbles up after retries, invoke `fallback_fn()` and tag the returned dict with `{"degraded": True, ...}` so the LLM never hallucinates missing data.

---

## How to Test

```bash
# Grade your starter/ implementation:
LAB_TARGET=starter python3 -m unittest discover -s 02-agent-development/hands-on/lab-01-resilient-tool-agent/tests -v

# Compare against reference solution:
LAB_TARGET=solution python3 -m unittest discover -s 02-agent-development/hands-on/lab-01-resilient-tool-agent/tests -v
```

## Stretch Goals
1. **Distributed Circuit Breaker**: Replace the in-memory `CircuitBreaker` state with Redis (`INCR` + `SETEX`) so multiple Kubernetes agent pods share breaker state.
2. **Respect `Retry-After`**: Extend `TransientFault` with an optional `retry_after_s: float` field and honor it when present.
