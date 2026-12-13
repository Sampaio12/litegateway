"""API-key authentication helpers."""
from __future__ import annotations
import hmac
def is_authorized(headers, valid_keys: list[str]) -> bool:
    if not valid_keys: return True
    key=headers.get("X-API-Key") or ""
    if not key:
        auth=headers.get("Authorization","")
        if auth.lower().startswith("bearer "): key=auth[7:].strip()
    return any(hmac.compare_digest(key, k) for k in valid_keys)
