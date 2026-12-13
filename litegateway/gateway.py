"""The gateway HTTP server (ThreadingHTTPServer)."""
from __future__ import annotations
import json, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .auth import is_authorized
from .balancer import RoundRobinBalancer
from .circuit import CircuitBreaker
from .config import GatewayConfig
from .metrics import Metrics
from .proxy import forward
from .ratelimit import RateLimiter
from .router import Router

class Gateway:
    def __init__(self, config: GatewayConfig):
        self.config=config.validate(); self.router=Router(config.routes)
        self.balancers={r.prefix: RoundRobinBalancer(r.backends) for r in config.routes}
        self.circuits={r.prefix: CircuitBreaker(config.circuit_failure_threshold, config.circuit_reset_seconds) for r in config.routes}
        self.limiters={r.prefix: RateLimiter(r.rate_limit_per_minute) for r in config.routes if r.rate_limit_per_minute}
        self.global_limiter=RateLimiter(config.global_rate_limit_per_minute) if config.global_rate_limit_per_minute else None
        self.metrics=Metrics()
    def handle(self, method, path, headers, body: bytes, client_ip="127.0.0.1"):
        """Core logic, transport-independent so it is unit-testable without sockets."""
        if path.split("?",1)[0]=="/__health": return 200, {"Content-Type":"application/json"}, json.dumps({"status":"ok"}).encode()
        if path.split("?",1)[0]=="/__metrics": return 200, {"Content-Type":"application/json"}, json.dumps(self.metrics.snapshot()).encode()
        if self.global_limiter and not self.global_limiter.allow(client_ip): return 429, {}, b'{"error":"rate limit exceeded"}'
        match=self.router.match(path)
        if match is None: self.metrics.record("-",404); return 404, {}, b'{"error":"no route"}'
        route=match.route
        if route.require_auth and not is_authorized(headers, self.config.api_keys):
            self.metrics.record(route.prefix,401); return 401, {}, b'{"error":"unauthorized"}'
        limiter=self.limiters.get(route.prefix)
        if limiter and not limiter.allow(client_ip): self.metrics.record(route.prefix,429); return 429, {}, b'{"error":"route rate limit exceeded"}'
        circuit=self.circuits[route.prefix]
        if not circuit.allow(): self.metrics.record(route.prefix,503); return 503, {}, b'{"error":"circuit open"}'
        backend=self.balancers[route.prefix].next()
        if backend is None: self.metrics.record(route.prefix,503); return 503, {}, b'{"error":"no healthy backend"}'
        query=("?"+path.split("?",1)[1]) if "?" in path else ""
        try:
            status, out_headers, data = forward(backend.url, method, match.upstream_path+query, headers, body, route.timeout_seconds)
            circuit.record_success() if status<500 else circuit.record_failure()
        except Exception:
            circuit.record_failure(); self.metrics.record(route.prefix,502); return 502, {}, b'{"error":"bad gateway"}'
        self.metrics.record(route.prefix, status)
        if self.config.enable_cors: out_headers["Access-Control-Allow-Origin"]="*"
        return status, out_headers, data
    def make_server(self):
        gw=self
        class Handler(BaseHTTPRequestHandler):
            def _run(self):
                length=int(self.headers.get("Content-Length") or 0); body=self.rfile.read(length) if length else b""
                status, headers, data = gw.handle(self.command, self.path, self.headers, body, self.client_address[0])
                self.send_response(status)
                for k,v in headers.items(): self.send_header(k,v)
                self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
            do_GET=do_POST=do_PUT=do_PATCH=do_DELETE=do_OPTIONS=_run
            def log_message(self, *a):
                if gw.config.log_requests: super().log_message(*a)
        return ThreadingHTTPServer((self.config.host, self.config.port), Handler)
    def serve_forever(self):
        server=self.make_server(); print(f"LiteGateway listening on {self.config.host}:{self.config.port}")
        try: server.serve_forever()
        except KeyboardInterrupt: pass
        finally: server.server_close()
