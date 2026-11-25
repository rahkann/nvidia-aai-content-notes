"""
Lab 01 (SOLUTION): Resilient & Idempotent Agent Tool Layer
==========================================================
Covers NCP-AAI Objectives 2.3 & 2.4 (Azure Transient Fault, Retry, Circuit Breaker).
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
        if self.state == BreakerState.OPEN:
            assert self.opened_at is not None
            if self.clock_fn() - self.opened_at < self.recovery_timeout:
                raise CircuitOpenError("Circuit breaker is OPEN; failing fast.")
            self.state = BreakerState.HALF_OPEN

        try:
            result = fn()
        except PermanentFault:
            raise
        except Exception:
            if self.state == BreakerState.HALF_OPEN:
                self.state = BreakerState.OPEN
                self.opened_at = self.clock_fn()
            else:
                self.failure_count += 1
                if self.failure_count >= self.failure_threshold:
                    self.state = BreakerState.OPEN
                    self.opened_at = self.clock_fn()
            raise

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
    for attempt in range(max_retries + 1):
        try:
            return fn()
        except (PermanentFault, CircuitOpenError):
            raise
        except TransientFault:
            if attempt >= max_retries:
                raise
            cap = min(max_delay, base_delay * (2**attempt))
            delay = rng_fn(0.0, cap)
            sleep_fn(delay)
    raise AssertionError("Unreachable")


class IdempotentToolExecutor:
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
