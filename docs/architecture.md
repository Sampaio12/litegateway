# Architecture

```
client -> Gateway.handle() -> global rate limit -> Router (longest prefix)
       -> per-route auth -> per-route rate limit -> CircuitBreaker
       -> RoundRobinBalancer -> proxy.forward() -> backend
       -> Metrics.record()
```

Every stage is a small, independently testable unit with no third-party
dependencies. `Gateway.handle()` is transport-independent: the HTTP server
is a thin adapter over it, which is why the integration tests can exercise
the full pipeline without mocking sockets beyond a real echo backend.

## Design decisions
- **Zero dependencies:** the standard library is enough for a gateway core
  and keeps the supply chain trivial to audit.
- **Fail closed:** auth failures return 401, an open circuit returns 503 and
  a dead backend returns 502 — never a silent pass-through.
- **Token bucket** per client/route smooths bursts better than fixed windows.
