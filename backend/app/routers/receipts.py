import logging

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from openai import (
    APIConnectionError,
    APITimeoutError,
    OpenAIError,
    RateLimitError,
)

from backend.app.processing import (
    ProcessingResult,
    process_receipt,
)
from backend.app.schemas import (
    ErrorResponse,
    ReceiptTextRequest,
)

logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/receipts",
    tags=["Receipts"],
)


def error_response(
    status_code: int,
    error_code: str,
    message: str,
) -> JSONResponse:

    error = ErrorResponse(
        error_code=error_code,
        message=message,
    )

    return JSONResponse(
        status_code=status_code,
        content=error.model_dump(),
    )


@router.post(
    "/extract",
    response_model=ProcessingResult,
    summary="Extract and validate ATM receipt text",
    description=(
        "Uses an LLM to extract structured ATM receipt data. "
        "Python independently calculates the cash total "
        "and identifies discrepancies requiring review."
    ),
    responses={
        502: {
            "model": ErrorResponse,
            "description": "Upstream AI service failure",
        },
        503: {
            "model": ErrorResponse,
            "description": "AI service unavailable",
        },
        504: {
            "model": ErrorResponse,
            "description": "AI service timeout",
        },
    },
)
def extract_receipt_endpoint(
    request: ReceiptTextRequest,
):
    try:
        return process_receipt(request.text)

    except APITimeoutError:
        logger.warning("LLM extraction timed out")

        return error_response(
            504,
            "LLM_TIMEOUT",
            "AI extraction service timed out.",
        )

    except RateLimitError:
        logger.warning("LLM rate limit encountered")

        return error_response(
            503,
            "LLM_RATE_LIMIT",
            "AI extraction is temporarily unavailable.",
        )

    except APIConnectionError:
        logger.exception("LLM connection failure")

        return error_response(
            502,
            "LLM_CONNECTION_ERROR",
            "Unable to contact AI extraction service.",
        )

    except OpenAIError:
        logger.exception("LLM API failure")

        return error_response(
            502,
            "LLM_UPSTREAM_ERROR",
            "AI extraction service failed.",
        )

    except ValueError:
        logger.exception("No usable extraction result")

        return error_response(
            502,
            "LLM_INVALID_OUTPUT",
            "AI extraction returned no usable result.",
        )

