"""Configuration loading and validation (JSON, no external deps)."""
from __future__ import annotations
import json
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class RouteConfig:
    prefix: str
    backends: list[str]
    strip_prefix: bool = False
    require_auth: bool = False
    rate_limit_per_minute: int | None = None
    timeout_seconds: float = 5.0
    def __post_init__(self):
        if not self.prefix.startswith("/"): raise ValueError(f"route prefix must start with '/': {self.prefix!r}")
        if not self.backends: raise ValueError(f"route {self.prefix!r} needs at least one backend")

@dataclass
class GatewayConfig:
    host: str = "127.0.0.1"
    port: int = 8080
    routes: list[RouteConfig] = field(default_factory=list)
    api_keys: list[str] = field(default_factory=list)
    global_rate_limit_per_minute: int | None = 600
    circuit_failure_threshold: int = 5
    circuit_reset_seconds: float = 30.0
    enable_cors: bool = True
    log_requests: bool = True
    def validate(self):
        if not (1 <= self.port <= 65535): raise ValueError("port out of range")
        seen=set()
        for r in self.routes:
            if r.prefix in seen: raise ValueError(f"duplicate route prefix: {r.prefix}")
            seen.add(r.prefix)
        return self

def load_config(path: str | Path) -> GatewayConfig:
    data=json.loads(Path(path).read_text(encoding="utf-8"))
    routes=[RouteConfig(**r) for r in data.pop("routes",[])]
    cfg=GatewayConfig(routes=routes, **data)
    return cfg.validate()

def default_config() -> GatewayConfig:
    return GatewayConfig(routes=[RouteConfig(prefix="/api", backends=["http://127.0.0.1:9001"])]).validate()
