from litegateway.ratelimit import TokenBucket, RateLimiter
class FakeClock:
    def __init__(self): self.t=0.0
    def __call__(self): return self.t
def test_bucket_exhausts_and_refills():
    c=FakeClock(); b=TokenBucket(2, 1.0, clock=c)
    assert b.allow() and b.allow() and not b.allow()
    c.t+=1.0; assert b.allow()
def test_limiter_is_per_key():
    rl=RateLimiter(1)
    assert rl.allow("a"); assert not rl.allow("a"); assert rl.allow("b")
