"""
Lab 01 (STARTER): Resilient & Idempotent Agent Tool Layer
=========================================================
Covers NCP-AAI Objectives 2.3 & 2.4 (Azure Transient Fault, Retry, Circuit Breaker).
Complete the 3 TODO blocks below, then verify with:
  LAB_TARGET=starter python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import random
import time
from enum import Enum
from typing import Any, Callable, TypeVar

T = TypeVar("T")


class TransientFault(Exception):
    """Retryable infrastructure error (e.g., HTTP 429, 503, network timeout)."""


class PermanentFault(Exception):
    """Non-retryable client/auth error (e.g., HTTP 400 Bad Request, 403 Forbidden)."""


class CircuitOpenError(Exception):
    """Raised immediately when CircuitBreaker is OPEN (fail-fast)."""


class BreakerState(str, Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"


class CircuitBreaker:
    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout: float = 5.0,
        clock_fn: Callable[[], float] = time.monotonic,
    ) -> None:
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.clock_fn = clock_fn
        self.state = BreakerState.CLOSED
        self.failure_count = 0
        self.opened_at: float | None = None

    def call(self, fn: Callable[[], T]) -> T:
        """
        TODO (Objective 2.4):
        Implement 3-state Circuit Breaker execution:
        1. If state == OPEN:
           - Check `self.clock_fn() - self.opened_at >= self.recovery_timeout`.
           - If NOT expired, raise `CircuitOpenError("Circuit breaker is OPEN")`.
           - If expired, transition `self.state = BreakerState.HALF_OPEN`.
        2. Try executing `result = fn()`:
           - On success: set `self.state = BreakerState.CLOSED`, `self.failure_count = 0`,
             `self.opened_at = None`, return `result`.
           - On `PermanentFault`: re-raise WITHOUT counting as a service-health failure.
           - On any other Exception:
             * If state == HALF_OPEN: immediately re-open (`state = OPEN`, `opened_at = clock_fn()`).
             * Else (CLOSED): increment `failure_count`; if `>= failure_threshold`,
               set `state = OPEN`, `opened_at = clock_fn()`.
             * Re-raise the exception.
        """
        if self.state == BreakerState.OPEN:
            if self.opened_at is None or self.clock_fn() - self.opened_at < self.recovery_timeout:
                raise CircuitOpenError("Circuit breaker is OPEN")
            self.state = BreakerState.HALF_OPEN

        try:
            result = fn()
        except PermanentFault:
            raise
        except Exception as e:
            if self.state == BreakerState.HALF_OPEN:
                self.state = BreakerState.OPEN
                self.opened_at = self.clock_fn()
            else:
                self.failure_count += 1
                if self.failure_count >= self.failure_threshold:
                    self.state = BreakerState.OPEN
                    self.opened_at = self.clock_fn()
            raise
        else:
            self.state = BreakerState.CLOSED
            self.failure_count = 0
            self.opened_at = None
            return result        


def retry_with_backoff_jitter(
    fn: Callable[[], T],
    max_retries: int = 3,
    base_delay: float = 0.1,
    max_delay: float = 2.0,
    sleep_fn: Callable[[float], None] = time.sleep,
    rng_fn: Callable[[float, float], float] = random.uniform,
) -> T:
    """
    TODO (Objective 2.4):
    Retry `fn()` ONLY on `TransientFault` up to `max_retries` retries (total attempts = max_retries + 1).
    - Immediately re-raise `PermanentFault` or `CircuitOpenError` with ZERO retries.
    - Between retries (attempt = 0, 1, ..., max_retries - 1):
      compute `cap = min(max_delay, base_delay * (2 ** attempt))`,
      `delay = rng_fn(0.0, cap)`, and call `sleep_fn(delay)`.
    - If all attempts raise `TransientFault`, re-raise the final `TransientFault`.
    """
    attempt = 0
    while True:
        try:
            return fn()
        except PermanentFault:
            raise
        except CircuitOpenError:
            raise
        except TransientFault as e:
            if attempt >= max_retries:
                raise
            cap = min(max_delay, base_delay * (2 ** attempt))
            delay = rng_fn(0.0, cap)
            sleep_fn(delay)
            attempt += 1

class IdempotentToolExecutor:
    """Wraps side-effecting agent tools with idempotency, retry, circuit breaker, and fallback."""

    def __init__(self, breaker: CircuitBreaker) -> None:
        self.breaker = breaker
        self.idempotency_cache: dict[str, dict[str, Any]] = {}

    def execute_with_fallback(
        self,
        idempotency_key: str,
        primary_fn: Callable[[], dict[str, Any]],
        fallback_fn: Callable[[], dict[str, Any]],
        max_retries: int = 2,
        sleep_fn: Callable[[float], None] = lambda _: None,
    ) -> dict[str, Any]:
        """
        TODO (Objectives 2.3, 2.4):
        1. If `idempotency_key` is already in `self.idempotency_cache`, return the cached dict
           immediately (do NOT call `primary_fn` again!).
        2. Try executing `retry_with_backoff_jitter(lambda: self.breaker.call(primary_fn), max_retries=max_retries, sleep_fn=sleep_fn)`.
           - On success: store in `self.idempotency_cache[idempotency_key]` and return it.
           - On `(CircuitOpenError, TransientFault)`: call `fb = fallback_fn()`,
             return `{**fb, "degraded": True}` (do NOT cache degraded fallbacks as committed!).
           - On `PermanentFault`: re-raise so caller/agent sees the permanent error explicitly.
        """
        if idempotency_key in self.idempotency_cache:
            return self.idempotency_cache[idempotency_key]
        try:
            result = retry_with_backoff_jitter(
                lambda: self.breaker.call(primary_fn),
                max_retries=max_retries,
                sleep_fn=sleep_fn,
            )
            self.idempotency_cache[idempotency_key] = result
            return result
        except (CircuitOpenError, TransientFault):
            fb = fallback_fn()
            return {**fb, "degraded": True}
        except PermanentFault:
            raise        
