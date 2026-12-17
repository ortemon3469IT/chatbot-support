import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.exceptions import AppError

logger = logging.getLogger(__name__)

VALIDATION_ERROR_DETAIL = "Validation error"
INTERNAL_ERROR_DETAIL = "Internal server error"
LOCATION_PREFIXES = {"body", "query", "path"}


def _field_name(location: tuple) -> str:
    parts = [str(part) for part in location if part not in LOCATION_PREFIXES]
    return ".".join(parts)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, error: AppError) -> JSONResponse:
        logger.warning("%s %s -> %s: %s", request.method, request.url.path, error.status_code, error.detail)
        return JSONResponse(
            status_code=error.status_code,
            content={"detail": error.detail},
            headers=error.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, error: RequestValidationError) -> JSONResponse:
        problems = [
            {"field": _field_name(item["loc"]), "message": item["msg"]}
            for item in error.errors()
        ]
        logger.warning(
            "%s %s -> 422: invalid fields %s",
            request.method,
            request.url.path,
            [problem["field"] for problem in problems],
        )
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": VALIDATION_ERROR_DETAIL, "errors": problems},
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, error: Exception) -> JSONResponse:
        logger.exception("Unhandled error on %s %s", request.method, request.url.path, exc_info=error)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": INTERNAL_ERROR_DETAIL},
        )
