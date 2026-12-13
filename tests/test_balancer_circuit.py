from litegateway.balancer import RoundRobinBalancer
from litegateway.circuit import CircuitBreaker
class FakeClock:
    def __init__(self): self.t=0.0
    def __call__(self): return self.t
def test_round_robin_cycles():
    b=RoundRobinBalancer(["http://a","http://b"])
    assert [b.next().url for _ in range(4)]==["http://a","http://b","http://a","http://b"]
def test_unhealthy_skipped():
    b=RoundRobinBalancer(["http://a","http://b"]); b.mark("http://a", False)
    assert b.next().url=="http://b"
def test_circuit_opens_and_recovers():
    c=FakeClock(); cb=CircuitBreaker(2, 10.0, clock=c)
    cb.record_failure(); assert cb.allow()
    cb.record_failure(); assert not cb.allow() and cb.state=="open"
    c.t+=11; assert cb.state=="half-open" and cb.allow()
    cb.record_success(); assert cb.state=="closed"
