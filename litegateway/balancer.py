"""Round-robin load balancing with health flags."""
from __future__ import annotations
import threading
from dataclasses import dataclass
@dataclass
class Backend:
    url: str
    healthy: bool = True
class RoundRobinBalancer:
    def __init__(self, urls: list[str]):
        self.backends=[Backend(u) for u in urls]; self.idx=0; self.lock=threading.Lock()
    def next(self) -> Backend | None:
        with self.lock:
            healthy=[b for b in self.backends if b.healthy]
            if not healthy: return None
            b=healthy[self.idx % len(healthy)]; self.idx+=1; return b
    def mark(self, url: str, healthy: bool):
        for b in self.backends:
            if b.url==url: b.healthy=healthy
