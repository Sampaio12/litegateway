"""Token-bucket rate limiting, thread-safe."""
from __future__ import annotations
import threading, time
class TokenBucket:
    def __init__(self, capacity: int, refill_per_second: float, clock=time.monotonic):
        self.capacity=float(capacity); self.refill=refill_per_second; self.clock=clock
        self.tokens=float(capacity); self.updated=clock(); self.lock=threading.Lock()
    def allow(self, cost: float=1.0) -> bool:
        with self.lock:
            now=self.clock(); elapsed=now-self.updated; self.updated=now
            self.tokens=min(self.capacity, self.tokens+elapsed*self.refill)
            if self.tokens>=cost: self.tokens-=cost; return True
            return False
class RateLimiter:
    """One bucket per key (client IP / API key / route)."""
    def __init__(self, per_minute: int, clock=time.monotonic):
        self.per_minute=per_minute; self.clock=clock; self.buckets: dict[str, TokenBucket]={}; self.lock=threading.Lock()
    def allow(self, key: str) -> bool:
        with self.lock:
            b=self.buckets.get(key)
            if b is None: b=TokenBucket(self.per_minute, self.per_minute/60.0, self.clock); self.buckets[key]=b
        return b.allow()
