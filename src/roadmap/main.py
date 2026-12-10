import json
import logging
import time
import uuid
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from roadmap.config import Settings
from roadmap.errors import ErrorBody
from roadmap.fake_llm import LLMError
from roadmap.llm import LLMClient, get_llm
from roadmap.models import SummarizeRequest, SummarizeResponse
from roadmap.retry import call_with_retry

logging.basicConfig(level=logging.INFO, format="%(message)s")
request_logger = logging.getLogger("roadmap.requests")
error_logger = logging.getLogger("roadmap.errors")


def build_prompt(request: SummarizeRequest) -> str:
    form = "as bullet points" if request.style == "bullets" else "as one paragraph"
    return (
        f"Summarize the following text {form}, "
        f"in at most {request.max_words} words.\n\n"
        f"{request.text}"
    )


def get_request_id(request: Request) -> str:
    """Read the ID set by the middleware; safe if the middleware never ran."""
    return getattr(request.state, "request_id", "unknown")


def error_response(
    request: Request,
    status: int,
    code: str,
    message: str,
    fields: list[str] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    request_id = get_request_id(request)
    body = ErrorBody(
        code=code, message=message, request_id=request_id, fields=fields or []
    )
    return JSONResponse(
        status_code=status,
        content=body.model_dump(),
        headers={"X-Request-ID": request_id, **(headers or {})},
    )


app = FastAPI()


@app.middleware("http")
async def application_middleware(request: Request, call_next):
    start = time.perf_counter()
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    response = await call_next(request)

    response.headers["X-Request-ID"] = request_id
    request_logger.info(
        json.dumps(
            {
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "latency_ms": int((time.perf_counter() - start) * 1000),
            }
        )
    )
    return response


@app.exception_handler(TimeoutError)
async def timeout_exception_handler(
    request: Request, exc: TimeoutError
) -> JSONResponse:
    return error_response(
        request, 504, "upstream_timeout", "The model took too long to respond."
    )


@app.exception_handler(LLMError)
async def llm_error_exception_handler(request: Request, exc: LLMError) -> JSONResponse:
    if exc.status_code == 429:
        return error_response(
            request,
            503,
            "upstream_rate_limited",
            "The model provider is busy. Try again shortly.",
            headers={"Retry-After": "5"},
        )
    if 500 <= exc.status_code <= 599:
        return error_response(
            request, 502, "upstream_error", "The model provider returned an error."
        )
    # Any other status (e.g. 401) means our own setup is wrong: alert on it.
    error_logger.error(
        json.dumps(
            {
                "request_id": get_request_id(request),
                "event": "provider_error",
                "provider_status": exc.status_code,
            }
        )
    )
    return error_response(
        request, 500, "internal_error", "An unexpected error occurred."
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    fields = [str(err["loc"][-1]) for err in exc.errors()]
    return error_response(
        request, 422, "invalid_request", "Invalid request parameters.", fields=fields
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    # Only our own 502 means a bad model reply; 404, 405 etc. keep their status.
    if exc.status_code == 502:
        return error_response(
            request, 502, "bad_model_output", "The model returned an unusable reply."
        )
    return error_response(request, exc.status_code, "http_error", str(exc.detail))


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    # Runs outside the middleware: log it here, with the traceback.
    error_logger.exception(
        json.dumps({"request_id": get_request_id(request), "event": "unhandled_error"})
    )
    return error_response(
        request, 500, "internal_error", "An unexpected error occurred."
    )


@app.post("/summarize")
async def summarize(
    req: SummarizeRequest, llm: Annotated[LLMClient, Depends(get_llm)]
) -> SummarizeResponse:
    settings = Settings()

    prompt = build_prompt(req)
    result = await call_with_retry(
        lambda: llm.complete(prompt),
        attempts=settings.retry_attempts,
        attempt_timeout=settings.llm_timeout_s,
        base=settings.retry_base_s,
    )

    word_count = len(result.text.split())
    if word_count == 0 or word_count > req.max_words * 1.5:
        raise HTTPException(status_code=502, detail="bad model output")

    return SummarizeResponse(
        summary=result.text,
        word_count=word_count,
        model=settings.llm_model,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        latency_ms=result.latency_ms,
    )
