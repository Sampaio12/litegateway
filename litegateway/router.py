"""Longest-prefix routing."""
from __future__ import annotations
from dataclasses import dataclass
from .config import RouteConfig
@dataclass
class RouteMatch:
    route: RouteConfig
    upstream_path: str
class Router:
    def __init__(self, routes: list[RouteConfig]):
        self.routes=sorted(routes, key=lambda r: len(r.prefix), reverse=True)
    def match(self, path: str) -> RouteMatch | None:
        clean=path.split("?",1)[0]
        for r in self.routes:
            if clean==r.prefix or clean.startswith(r.prefix.rstrip("/")+"/") or r.prefix=="/":
                upstream=clean[len(r.prefix):] or "/" if r.strip_prefix else clean
                if not upstream.startswith("/"): upstream="/"+upstream
                return RouteMatch(route=r, upstream_path=upstream)
        return None
