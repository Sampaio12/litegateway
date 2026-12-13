"""In-memory request metrics."""
from __future__ import annotations
import threading
from collections import Counter
class Metrics:
    def __init__(self): self.lock=threading.Lock(); self.total=0; self.by_status=Counter(); self.by_route=Counter(); self.errors=0
    def record(self, route: str, status: int):
        with self.lock:
            self.total+=1; self.by_status[str(status)]+=1; self.by_route[route]+=1
            if status>=500: self.errors+=1
    def snapshot(self) -> dict:
        with self.lock: return {"total_requests":self.total,"errors":self.errors,"by_status":dict(self.by_status),"by_route":dict(self.by_route)}
