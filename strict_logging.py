import json
import hmac
import hashlib
import logging
import os

SENSITIVE_KEYS = {
    "password",
    "pass",
    "secret",
    "token",
    "api_key",
    "apikey",
    "authorization",
    "cookie",
    "set-cookie",
    "session",
    "jwt",
}

def get_logger():
    logger = logging.getLogger("strict")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(_JsonFormatter())
    logger.addHandler(handler)
    logger.propagate = False
    return logger

class _JsonFormatter(logging.Formatter):
    def format(self, record):
        msg = record.msg
        if not isinstance(msg, dict):
            msg = {"message": str(msg)}
        msg["level"] = record.levelname
        return json.dumps(msg, ensure_ascii=True, separators=(",", ":"))

def sanitize_dict(obj):
    if not isinstance(obj, dict):
        return {}
    out = {}
    for k, v in obj.items():
        lk = str(k).lower()
        if lk in SENSITIVE_KEYS:
            out[k] = "[REDACTED]"
            continue
        if isinstance(v, dict):
            out[k] = sanitize_dict(v)
            continue
        if isinstance(v, list):
            out[k] = "[REDACTED]" if lk in SENSITIVE_KEYS else _sanitize_list(v)
            continue
        if lk in {"email"}:
            out[k] = "[REDACTED]"
            continue
        out[k] = v
    return out

def _sanitize_list(values):
    return ["[REDACTED]" for _ in values]

def hmac_identifier(value):
    key = os.environ.get("STRICT_LOG_HMAC_KEY", "dev-only-change-me").encode("utf-8")
    data = (value or "").encode("utf-8")
    digest = hmac.new(key, data, hashlib.sha256).hexdigest()
    return digest
