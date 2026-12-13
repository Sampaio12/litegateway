import json, pytest
from litegateway.auth import is_authorized
from litegateway.config import load_config, RouteConfig
def test_route_must_start_with_slash():
    with pytest.raises(ValueError): RouteConfig("api",["http://a"])
def test_load_config(tmp_path):
    p=tmp_path/"c.json"; p.write_text(json.dumps({"port":9000,"routes":[{"prefix":"/api","backends":["http://127.0.0.1:1"]}]}))
    cfg=load_config(p); assert cfg.port==9000 and cfg.routes[0].prefix=="/api"
def test_auth_header_and_bearer():
    class H(dict):
        def get(self,k,d=None): return super().get(k,d)
    assert is_authorized(H({"X-API-Key":"secret"}), ["secret"])
    assert is_authorized(H({"Authorization":"Bearer secret"}), ["secret"])
    assert not is_authorized(H({"X-API-Key":"wrong"}), ["secret"])
    assert is_authorized(H(), [])
