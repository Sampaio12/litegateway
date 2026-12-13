"""HTTP reverse-proxy forwarding using only the standard library."""
from __future__ import annotations
import http.client
from urllib.parse import urlparse
HOP={"connection","keep-alive","proxy-authenticate","proxy-authorization","te","trailers","transfer-encoding","upgrade","host","content-length"}
def forward(backend_url: str, method: str, path: str, headers, body: bytes, timeout: float):
    parsed=urlparse(backend_url); conn_cls=http.client.HTTPSConnection if parsed.scheme=="https" else http.client.HTTPConnection
    conn=conn_cls(parsed.hostname, parsed.port, timeout=timeout)
    fwd={k:v for k,v in headers.items() if k.lower() not in HOP}
    fwd["Host"]=parsed.netloc
    base=parsed.path.rstrip("/"); target=base+path if base else path
    conn.request(method, target, body=body or None, headers=fwd)
    resp=conn.getresponse(); data=resp.read()
    out={k:v for k,v in resp.getheaders() if k.lower() not in HOP}
    return resp.status, out, data
