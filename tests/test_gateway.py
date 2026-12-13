import json, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from litegateway.config import GatewayConfig, RouteConfig
from litegateway.gateway import Gateway
class Echo(BaseHTTPRequestHandler):
    def do_GET(self):
        body=json.dumps({"path":self.path}).encode(); self.send_response(200); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self,*a): pass
def start_echo():
    s=HTTPServer(("127.0.0.1",0), Echo); threading.Thread(target=s.serve_forever,daemon=True).start(); return s
def test_proxy_health_metrics_and_404():
    echo=start_echo(); port=echo.server_address[1]
    gw=Gateway(GatewayConfig(routes=[RouteConfig("/api",[f"http://127.0.0.1:{port}"], strip_prefix=True)], global_rate_limit_per_minute=None))
    status,_,data=gw.handle("GET","/api/hello",{},b"")
    assert status==200 and json.loads(data)=={"path":"/hello"}
    assert gw.handle("GET","/__health",{},b"")[0]==200
    assert gw.handle("GET","/nope",{},b"")[0]==404
    snap=json.loads(gw.handle("GET","/__metrics",{},b"")[2]); assert snap["total_requests"]>=2
    echo.shutdown()
def test_auth_required():
    gw=Gateway(GatewayConfig(routes=[RouteConfig("/secure",["http://127.0.0.1:1"], require_auth=True)], api_keys=["k1"], global_rate_limit_per_minute=None))
    assert gw.handle("GET","/secure/x",{},b"")[0]==401
