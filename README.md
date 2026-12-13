# LiteGateway

> A lightweight, **zero-dependency API gateway** in pure Python — routing, load balancing, rate limiting, API-key auth, circuit breaking and metrics in one small, auditable codebase.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Dependencies](https://img.shields.io/badge/dependencies-zero-green)
![Tests](https://img.shields.io/badge/tests-14%20passing-brightgreen)

## Why this exists

Real gateways (Kong, NGINX, Traefik) are powerful but heavy when you just need to put several small services behind one entry point, protect them, and see what is happening. LiteGateway shows the **core mechanics of a gateway** — the same patterns the big tools use — implemented from scratch with only the Python standard library, so every line can be read, tested and explained in an interview or a code review.

## Features

- **Longest-prefix routing** with optional prefix stripping
- **Round-robin load balancing** across multiple backends, with health flags
- **Token-bucket rate limiting** — global and per-route, per client
- **API-key authentication** (`X-API-Key` header or `Authorization: Bearer`), compared in constant time
- **Circuit breaker** per route (closed → open → half-open) so a failing backend stops receiving traffic
- **Built-in endpoints:** `/__health` and `/__metrics` (requests by status and route)
- **CORS header**, hop-by-hop header filtering, configurable timeouts
- **JSON configuration** with validation — no code changes to add a route
- **Zero third-party dependencies** — runs anywhere Python 3.11+ runs

## Quick start

```bash
# 1. Start a demo backend
python examples/echo_backend.py          # listens on 127.0.0.1:9001

# 2. Start the gateway with the example config
python -m litegateway --config examples/config.json

# 3. Call through the gateway
curl http://127.0.0.1:8080/api/hello     # -> {"hello": "world", "path": "/hello"}
curl http://127.0.0.1:8080/__health      # -> {"status": "ok"}
curl http://127.0.0.1:8080/__metrics
curl -H "X-API-Key: dev-only-change-me" http://127.0.0.1:8080/secure/data
```

## Configuration

See [`examples/config.json`](examples/config.json). Each route defines a URL prefix, one or more backends, and optional `strip_prefix`, `require_auth`, `rate_limit_per_minute` and `timeout_seconds`.

## Architecture

See [`docs/architecture.md`](docs/architecture.md). Every stage of the request pipeline (routing, auth, limiting, circuit, balancing, proxying, metrics) is a separate, unit-tested module.

## Tests

```bash
python -m pytest -q
# 14 passed
```

The suite covers routing, token-bucket refill with a fake clock, round-robin and unhealthy-backend skipping, circuit-breaker state transitions, config validation, constant-time auth, and a full integration test that proxies a real HTTP echo backend.

## Project structure

```
litegateway/   gateway.py router.py proxy.py balancer.py circuit.py
               ratelimit.py auth.py metrics.py config.py __main__.py
examples/      config.json, echo_backend.py
tests/         5 test modules, 14 tests
docs/          architecture.md
```

## Security notes

- API keys in the example config are placeholders — use real secrets from your environment in production, never commit them.
- LiteGateway is a learning/production-lite tool: for internet-facing, high-traffic production, put it behind TLS termination and consider a battle-tested gateway.
- Constant-time key comparison (`hmac.compare_digest`) avoids timing leaks.

## Roadmap

- Weighted balancing, retry with backoff, request-ID propagation, JSON access logs, hot config reload.

## License

MIT © Marcelo Sampaio — see [LICENSE](LICENSE).

## Author

**Marcelo Sampaio** — IT Specialist & Cybersecurity, Brasília, Brazil.
GitHub: [@Sampaio12](https://github.com/Sampaio12)
