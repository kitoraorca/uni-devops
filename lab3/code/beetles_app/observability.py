import json
import logging
import sys
import time
import uuid
from datetime import datetime, timezone

import psycopg2
from fastapi import Request
from fastapi.responses import JSONResponse
from metrics import HTTP_REQUESTS, HTTP_ERRORS, HTTP_DURATION

logger = logging.getLogger("beetles.observability")
logger.setLevel(logging.INFO)
logger.propagate = False

handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(handler)

logging.getLogger("uvicorn.access").disabled = True


async def request_logging(request: Request, call_next):
    request_id = uuid.uuid4().hex
    started = time.perf_counter()
    component = "application"
    error_type = None

    try:
        response = await call_next(request)
    except Exception as exc:
        error_type = type(exc).__name__

        if isinstance(exc, psycopg2.Error):
            component = "database"

        response = JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

    status = response.status_code
    duration = (time.perf_counter() - started) * 1000

    route = request.scope.get("route")
    path = getattr(route, "path", "unknown")

    if status >= 500:
        level = "ERROR"
    elif status >= 400:
        level = "WARNING"
    else:
        level = "INFO"

    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "event": "http_request",
        "method": request.method,
        "path": path,
        "status_code": status,
        "result": "success" if status < 400 else "error",
        "request_id": request_id,
        "duration_ms": round(duration, 2),
        "component": component,
        "error_type": error_type,
    }

    logger.log(
        getattr(logging, level),
        json.dumps(event, ensure_ascii=False),
    )

    if path != "/metrics":
        HTTP_REQUESTS.labels(request.method, path, str(status)).inc()
        HTTP_DURATION.labels(request.method, path).observe(duration / 1000)
        if status >= 400:
            HTTP_ERRORS.labels(str(status)).inc()

    response.headers["X-Request-ID"] = request_id
    return response
