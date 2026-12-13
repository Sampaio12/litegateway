"""Tiny echo backend for trying LiteGateway locally: python -m examples.echo_backend"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        b=json.dumps({"hello":"world","path":self.path}).encode(); self.send_response(200); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self,*a): pass
if __name__=="__main__": HTTPServer(("127.0.0.1",9001),H).serve_forever()
