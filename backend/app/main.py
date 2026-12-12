import logging
import sys
from os import getenv
from time import gmtime, perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from starlette.exceptions import HTTPException

from .api import public_router, router
from .auth import router as auth_router
from .config import get_settings
from .errors import APIError, api_error_handler, current_request_id, routing_error_handler, unhandled_error_handler, validation_error_handler
from .voice import VOICE_CONNECTION_HEADER


settings = get_settings()
HTTP_METHODS = {"GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "CONNECT", "TRACE"}

request_logger = logging.getLogger("app.requests")
request_logger.setLevel(logging.INFO)
request_logger.propagate = False
request_log_handler = logging.StreamHandler(sys.stdout)
request_log_formatter = logging.Formatter(
    "%(asctime)s %(levelname)-7s %(name)s %(message)s", datefmt="%Y-%m-%dT%H:%M:%SZ"
)
request_log_formatter.converter = gmtime
request_log_handler.setFormatter(request_log_formatter)
request_logger.addHandler(request_log_handler)

tags_metadata = [
    {"name": "auth", "description": "Kakao OAuth login, session issuance, and logout"},
    {"name": "users", "description": "Current user profile and consultation display-name settings"},
    {"name": "consultations", "description": "Consultation creation, recovery, listing, and termination"},
    {"name": "cards", "description": "Server-side deck selection and sequential card reveal"},
    {"name": "voice", "description": "OpenAI Realtime credentials and Typecast audio streaming"},
    {"name": "reports", "description": "Private report creation and retrieval"},
    {"name": "shares", "description": "Public share previews without private report content"},
    {"name": "events", "description": "Client UX events for connection, playback, and page lifecycle"},
    {"name": "system", "description": "Service health checks"},
]


app = FastAPI(
    title="Ten Minutes API",
    version="0.1.0",
    description=(
        "API for voice-based tarot consultations, authentication, card selection, reports, and sharing. "
        "All endpoints except authentication require an HttpOnly service-session cookie. "
        "Each endpoint documents its success response and the error responses it may return."
    ),
    openapi_tags=tags_metadata,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.public_web_origin.rstrip("/")],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "OPTIONS"],
    allow_headers=["Content-Type", "Idempotency-Key"],
    expose_headers=[VOICE_CONNECTION_HEADER],
)
app.add_exception_handler(HTTPException, routing_error_handler)
app.add_exception_handler(APIError, api_error_handler)
app.add_exception_handler(RequestValidationError, validation_error_handler)
app.add_exception_handler(Exception, unhandled_error_handler)


@app.middleware("http")
async def request_id(request: Request, call_next):
    request.state.request_id = f"req_{uuid4().hex}"
    token = current_request_id.set(request.state.request_id)
    log_request = getenv("VERCEL_ENV") == "preview" and getenv("VERCEL_GIT_COMMIT_REF") == "dev"
    started = perf_counter() if log_request else None
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
    finally:
        current_request_id.reset(token)
        if started is not None:
            level = logging.INFO
            if status >= 500:
                level = logging.ERROR
            elif status >= 400:
                level = logging.WARNING
            request_logger.log(
                level,
                "api_request method=%s status=%d route=%s duration_ms=%.2f request_id=%s",
                request.method if request.method in HTTP_METHODS else "OTHER",
                status,
                getattr(request.scope.get("route"), "path", "<unmatched>"),
                (perf_counter() - started) * 1000,
                request.state.request_id,
            )
    response.headers["X-Request-Id"] = request.state.request_id
    return response


@app.get(
    "/health",
    tags=["system"],
    summary="Check service health",
    description="Checks whether the FastAPI process can accept requests without authentication or a database query.",
)
def health():
    return {"status": "ok"}


app.include_router(auth_router)
app.include_router(router)
app.include_router(public_router)
