import logging
import time

from fastapi import FastAPI, Request

logger = logging.getLogger("app.requests")

MILLISECONDS_IN_SECOND = 1000


def register_request_logging(app: FastAPI) -> None:
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        started_at = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            duration_ms = (time.perf_counter() - started_at) * MILLISECONDS_IN_SECOND
            logger.error("%s %s -> 500 (%.1f ms)", request.method, request.url.path, duration_ms)
            raise
        duration_ms = (time.perf_counter() - started_at) * MILLISECONDS_IN_SECOND
        logger.info(
            "%s %s -> %s (%.1f ms)",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )
        return response
