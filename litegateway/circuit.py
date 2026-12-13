"""Circuit breaker: closed -> open -> half-open."""
from __future__ import annotations
import threading, time
class CircuitBreaker:
    def __init__(self, failure_threshold: int=5, reset_seconds: float=30.0, clock=time.monotonic):
        self.threshold=failure_threshold; self.reset=reset_seconds; self.clock=clock
        self.failures=0; self.opened_at: float|None=None; self.lock=threading.Lock()
    @property
    def state(self) -> str:
        with self.lock:
            if self.opened_at is None: return "closed"
            return "half-open" if self.clock()-self.opened_at>=self.reset else "open"
    def allow(self) -> bool: return self.state!="open"
    def record_success(self):
        with self.lock: self.failures=0; self.opened_at=None
    def record_failure(self):
        with self.lock:
            self.failures+=1
            if self.failures>=self.threshold: self.opened_at=self.clock()
