"""Minimal JWT-like token generator and validator using HMAC-SHA256 (stdlib only).

NOT A PRODUCTION IMPLEMENTATION — educational only.
"""
import json
import base64
import hmac
import hashlib
import time


def b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode('ascii')


def b64u_decode(s: str) -> bytes:
    padding = '=' * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + padding)


def make_token(payload: dict, secret: str, expire_seconds: int = 3600) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    payload = dict(payload)
    payload['exp'] = int(time.time()) + expire_seconds
    s = b64u(json.dumps(header, separators=(',', ':')).encode()) + '.' + b64u(json.dumps(payload, separators=(',', ':')).encode())
    sig = hmac.new(secret.encode(), s.encode(), hashlib.sha256).digest()
    return s + '.' + b64u(sig)


def verify_token(token: str, secret: str) -> dict:
    parts = token.split('.')
    if len(parts) != 3:
        raise ValueError('invalid token format')
    header_b, payload_b, sig_b = parts
    unsigned = header_b + '.' + payload_b
    expected_sig = hmac.new(secret.encode(), unsigned.encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(b64u(expected_sig), sig_b):
        raise ValueError('invalid signature')
    payload = json.loads(b64u_decode(payload_b))
    if 'exp' in payload and time.time() > payload['exp']:
        raise ValueError('token expired')
    return payload


if __name__ == "__main__":
    secret = 'devsecret'
    tok = make_token({'user': 'alice', 'roles': ['admin']}, secret)
    print('token:', tok)
    print('verify ->', verify_token(tok, secret))
