import os
import time
import uuid
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from strict_lock import try_acquire_lock, release_lock
from strict_logging import get_logger, sanitize_dict, hmac_identifier
import asyncio

app = FastAPI(title="strict-middleware-demo", version="1.0.0")

LOG = get_logger()
LOCK_PATH = os.environ.get("STRICT_LOCK_PATH", "/tmp/strict_middleware_demo.lock")

@app.middleware("http")
async def request_context(request: Request, call_next):
    request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
    request.state.request_id = request_id
    start = time.time()
    try:
        response = await call_next(request)
        return response
    finally:
        duration_ms = int((time.time() - start) * 1000)
        LOG.info({
            "event": "request_end",
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": getattr(request.state, "status_code", None),
            "duration_ms": duration_ms,
        })

@app.post("/process")
async def process(payload: dict, request: Request):
    request_id = request.state.request_id
    locked, fd = try_acquire_lock(LOCK_PATH)
    if not locked:
        request.state.status_code = 429
        LOG.warning({
            "event": "lock_busy",
            "request_id": request_id,
            "path": "/process",
        })
        return JSONResponse(
            status_code=429,
            content={"status": "error", "error_code": "busy", "request_id": request_id},
            headers={"Retry-After": "1"},
        )

    try:
        safe_payload = sanitize_dict(payload)
        email = payload.get("email", "")
        user_hash = hmac_identifier(email)
        LOG.info({
            "event": "process_start",
            "request_id": request_id,
            "user_hash": user_hash,
            "payload": safe_payload,
        })
        
        ## simulation d'un traitement long par ajout d'un sleep (non bloquant pour lasser entrer la seconde requete dans le ghandler)
        await asyncio.sleep(2) 

        request.state.status_code = 200
        return {"status": "ok", "request_id": request_id}
    finally:
        release_lock(fd)
