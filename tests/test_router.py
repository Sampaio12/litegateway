from litegateway.config import RouteConfig
from litegateway.router import Router
def test_longest_prefix_wins():
    r=Router([RouteConfig("/api",["http://a"]), RouteConfig("/api/users",["http://b"])])
    assert r.match("/api/users/1").route.backends==["http://b"]
def test_strip_prefix():
    r=Router([RouteConfig("/api",["http://a"], strip_prefix=True)])
    assert r.match("/api/hello").upstream_path=="/hello"
def test_no_match():
    r=Router([RouteConfig("/api",["http://a"])])
    assert r.match("/other") is None
def test_query_ignored_for_matching():
    r=Router([RouteConfig("/api",["http://a"])])
    assert r.match("/api/x?y=1") is not None
