"""
Comprehensive error handlers for the FastAPI application.
Provides centralized exception handling with consistent error responses.
"""

import traceback
from typing import Union, Dict, Any

from fastapi import Request, HTTPException
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.settings import settings
from app.core.logging import log_exception
from app.middleware.response_middleware import ResponseMiddleware
from app.models.exceptions import (
    BaseAppException,
    LeetCodeAPIError,
    ValidationError as CustomValidationError,
    RateLimitError,
    CacheError,
    UserNotFoundError,
    ProblemNotFoundError,
    ContestNotFoundError,
    NetworkTimeoutError,
    DataProcessingError,
)

def _extract_request_context(request: Request) -> Dict[str, Any]:
    """
    Extract request context for logging.
    
    Args:
        request: The incoming HTTP request
        
    Returns:
        Dictionary containing request context
    """
    context = {
        "method": request.method,
        "path": request.url.path,
        "query_params": dict(request.query_params),
    }
    
    # Add request_id if available
    if hasattr(request.state, "request_id"):
        context["request_id"] = request.state.request_id
    
    # Add client IP
    if request.client:
        context["client_ip"] = request.client.host
    
    # Add user agent
    if "user-agent" in request.headers:
        context["user_agent"] = request.headers["user-agent"]
    
    return context


def _log_exception_with_traceback(
    exc: Exception,
    request: Request,
    additional_context: Dict[str, Any] = None
) -> None:
    """
    Log exception with full traceback and context.
    
    Args:
        exc: The exception that was raised
        request: The incoming HTTP request
        additional_context: Additional context to include in logs
    """
    if not settings.CAPTURE_TRACEBACK:
        return
    
    # Extract request context
    context = _extract_request_context(request)
    
    # Add additional context if provided
    if additional_context:
        context.update(additional_context)
    
    # Add exception-specific context if it's a BaseAppException
    if isinstance(exc, BaseAppException):
        context.update(exc.context)
    
    # Capture full traceback
    tb = traceback.format_exception(type(exc), exc, exc.__traceback__)
    traceback_str = "".join(tb)
    
    # Log exception with full context
    log_exception(
        exc=exc,
        context=context if settings.LOG_EXCEPTION_CONTEXT else None,
        traceback_str=traceback_str
    )


async def http_exception_handler(
    request: Request, 
    exc: Union[HTTPException, StarletteHTTPException]
) -> ResponseMiddleware:
    """
    Handle HTTP exceptions with consistent response format.
    
    Args:
        request: The incoming HTTP request
        exc: The HTTP exception that was raised
        
    Returns:
        JSONResponse: Formatted error response
    """
    # Log exception with traceback
    _log_exception_with_traceback(exc, request)
    
    # Map HTTP status codes to error keys
    error_key_mapping = {
        400: "VALIDATION_ERROR",
        401: "AUTHENTICATION_ERROR",
        403: "AUTHORIZATION_ERROR",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
        409: "CONFLICT",
        422: "UNPROCESSABLE_ENTITY",
        429: "RATE_LIMIT_EXCEEDED",
        500: "INTERNAL_ERROR",
        501: "NOT_IMPLEMENTED",
        502: "BAD_GATEWAY",
        503: "SERVICE_UNAVAILABLE",
        504: "GATEWAY_TIMEOUT",
    }
    
    error_key = error_key_mapping.get(exc.status_code, "INTERNAL_ERROR")
    
    # Sanitize error details in production
    details = str(exc.detail) if exc.detail else None
    if not settings.DEBUG and exc.status_code >= 500:
        details = "An internal error occurred"
    
    return ResponseMiddleware.error_response(
        error_key=error_key,
        details=details,
        status_code=exc.status_code
    )


async def validation_exception_handler(
    request: Request, 
    exc: RequestValidationError
) -> ResponseMiddleware:
    """
    Handle FastAPI request validation errors with detailed error information.
    
    Args:
        request: The incoming HTTP request
        exc: The validation exception that was raised
        
    Returns:
        JSONResponse: Formatted validation error response
    """
    # Log exception with traceback
    _log_exception_with_traceback(exc, request, {"validation_errors": exc.errors()})
    
    return ResponseMiddleware.validation_error_response(
        validation_errors=exc.errors(),
        details="Request validation failed"
    )


async def pydantic_validation_exception_handler(
    request: Request, 
    exc: ValidationError
) -> ResponseMiddleware:
    """
    Handle Pydantic validation errors.
    
    Args:
        request: The incoming HTTP request
        exc: The Pydantic validation exception that was raised
        
    Returns:
        JSONResponse: Formatted validation error response
    """
    # Log exception with traceback
    _log_exception_with_traceback(exc, request, {"validation_errors": exc.errors()})
    
    return ResponseMiddleware.validation_error_response(
        validation_errors=exc.errors(),
        details="Data validation failed"
    )


async def leetcode_api_exception_handler(
    request: Request, 
    exc: LeetCodeAPIError
) -> ResponseMiddleware:
    """
    Handle LeetCode API communication errors.
    
    Args:
        request: The incoming HTTP request
        exc: The LeetCode API exception that was raised
        
    Returns:
        JSONResponse: Formatted error response
    """
    # Log exception with traceback
    _log_exception_with_traceback(exc, request)
    
    # Determine appropriate status code
    status_code = exc.status_code or settings.RESPONSE_CODES["SERVICE_UNAVAILABLE"]
    
    # Choose appropriate error key based on the error details
    if "timeout" in exc.message.lower():
        error_key = "NETWORK_TIMEOUT"
    elif "unavailable" in exc.message.lower() or "down" in exc.message.lower():
        error_key = "LEETCODE_API_UNAVAILABLE"
    else:
        error_key = "LEETCODE_API_ERROR"
    
    # Sanitize error details in production for 5xx errors
    details = exc.message
    if not settings.DEBUG and status_code >= 500:
        details = settings.ERROR_MESSAGES.get(error_key, "Service error occurred")
    
    return ResponseMiddleware.error_response(
        error_key=error_key,
        details=details,
        status_code=status_code
    )


async def custom_validation_exception_handler(
    request: Request, 
    exc: CustomValidationError
) -> ResponseMiddleware:
    """
    Handle custom validation errors.
    
    Args:
        request: The incoming HTTP request
        exc: The custom validation exception that was raised
        
    Returns:
        JSONResponse: Formatted validation error response
    """
    # Log exception with traceback
    _log_exception_with_traceback(exc, request)
    
    details = exc.message
    if exc.field:
        details = f"Field '{exc.field}': {exc.message}"
        if exc.value is not None:
            details += f" (provided value: {exc.value})"
    
    return ResponseMiddleware.error_response(
        error_key="VALIDATION_ERROR",
        details=details,
        status_code=settings.RESPONSE_CODES["BAD_REQUEST"]
    )


async def rate_limit_exception_handler(
    request: Request, 
    exc: RateLimitError
) -> ResponseMiddleware:
    """
    Handle rate limit exceeded errors.
    
    Args:
        request: The incoming HTTP request
        exc: The rate limit exception that was raised
        
    Returns:
        JSONResponse: Formatted rate limit error response
    """
    # Log exception with traceback
    _log_exception_with_traceback(exc, request)
    
    details = exc.message
    if exc.retry_after:
        details += f" Retry after {exc.retry_after} seconds."
    if exc.limit:
        details += f" Limit: {exc.limit} requests."
    
    return ResponseMiddleware.error_response(
        error_key="RATE_LIMIT_EXCEEDED",
        details=details,
        status_code=settings.RESPONSE_CODES["RATE_LIMITED"]
    )


async def cache_exception_handler(
    request: Request, 
    exc: CacheError
) -> ResponseMiddleware:
    """
    Handle cache operation errors.
    
    Args:
        request: The incoming HTTP request
        exc: The cache exception that was raised
        
    Returns:
        JSONResponse: Formatted cache error response
    """
    # Log exception with traceback
    _log_exception_with_traceback(exc, request)
    
    details = exc.message
    if exc.operation:
        details = f"Cache {exc.operation} failed: {exc.message}"
    if exc.key:
        details += f" (key: {exc.key})"
    
    # Sanitize error details in production
    if not settings.DEBUG:
        details = "Cache operation failed"
    
    return ResponseMiddleware.error_response(
        error_key="CACHE_ERROR",
        details=details,
        status_code=settings.RESPONSE_CODES["SERVER_ERROR"]
    )


async def user_not_found_exception_handler(
    request: Request, 
    exc: UserNotFoundError
) -> ResponseMiddleware:
    """
    Handle user not found errors.
    
    Args:
        request: The incoming HTTP request
        exc: The user not found exception that was raised
        
    Returns:
        JSONResponse: Formatted user not found error response
    """
    # Log exception with traceback
    _log_exception_with_traceback(exc, request)
    
    return ResponseMiddleware.error_response(
        error_key="USER_NOT_FOUND",
        details=f"User '{exc.username}' not found",
        status_code=settings.RESPONSE_CODES["NOT_FOUND"]
    )


async def problem_not_found_exception_handler(
    request: Request, 
    exc: ProblemNotFoundError
) -> ResponseMiddleware:
    """
    Handle problem not found errors.
    
    Args:
        request: The incoming HTTP request
        exc: The problem not found exception that was raised
        
    Returns:
        JSONResponse: Formatted problem not found error response
    """
    # Log exception with traceback
    _log_exception_with_traceback(exc, request)
    
    return ResponseMiddleware.error_response(
        error_key="PROBLEM_NOT_FOUND",
        details=f"Problem '{exc.identifier}' not found",
        status_code=settings.RESPONSE_CODES["NOT_FOUND"]
    )


async def contest_not_found_exception_handler(
    request: Request, 
    exc: ContestNotFoundError
) -> ResponseMiddleware:
    """
    Handle contest not found errors.
    
    Args:
        request: The incoming HTTP request
        exc: The contest not found exception that was raised
        
    Returns:
        JSONResponse: Formatted contest not found error response
    """
    # Log exception with traceback
    _log_exception_with_traceback(exc, request)
    
    return ResponseMiddleware.error_response(
        error_key="CONTEST_NOT_FOUND",
        details=f"Contest '{exc.identifier}' not found",
        status_code=settings.RESPONSE_CODES["NOT_FOUND"]
    )


async def network_timeout_exception_handler(
    request: Request, 
    exc: NetworkTimeoutError
) -> ResponseMiddleware:
    """
    Handle network timeout errors.
    
    Args:
        request: The incoming HTTP request
        exc: The network timeout exception that was raised
        
    Returns:
        JSONResponse: Formatted network timeout error response
    """
    # Log exception with traceback
    _log_exception_with_traceback(exc, request)
    
    details = exc.message
    if exc.timeout_duration:
        details += f" (timeout: {exc.timeout_duration}s)"
    
    return ResponseMiddleware.error_response(
        error_key="NETWORK_TIMEOUT",
        details=details,
        status_code=settings.RESPONSE_CODES["GATEWAY_TIMEOUT"]
    )


async def data_processing_exception_handler(
    request: Request, 
    exc: DataProcessingError
) -> ResponseMiddleware:
    """
    Handle data processing errors.
    
    Args:
        request: The incoming HTTP request
        exc: The data processing exception that was raised
        
    Returns:
        JSONResponse: Formatted data processing error response
    """
    # Log exception with traceback
    _log_exception_with_traceback(exc, request)
    
    # Sanitize error details in production
    details = exc.message if settings.DEBUG else "Error processing data"
    
    return ResponseMiddleware.error_response(
        error_key="DATA_PROCESSING_ERROR",
        details=details,
        status_code=settings.RESPONSE_CODES["SERVER_ERROR"]
    )


async def general_exception_handler(
    request: Request, 
    exc: Exception
) -> ResponseMiddleware:
    """
    Handle all other unhandled exceptions with generic error response.
    
    Args:
        request: The incoming HTTP request
        exc: The unhandled exception that was raised
        
    Returns:
        JSONResponse: Formatted generic error response
    """
    # Log exception with traceback
    _log_exception_with_traceback(exc, request)
    
    # Determine if this is a client error (4xx) or server error (5xx)
    # Most unhandled exceptions are server errors
    status_code = settings.RESPONSE_CODES["SERVER_ERROR"]
    
    # Sanitize error details in production
    details = str(exc) if settings.DEBUG else "An unexpected error occurred"
    
    return ResponseMiddleware.error_response(
        error_key="INTERNAL_ERROR",
        details=details,
        status_code=status_code
    )


# Exception handler registry for easy registration
EXCEPTION_HANDLERS = {
    HTTPException: http_exception_handler,
    StarletteHTTPException: http_exception_handler,
    RequestValidationError: validation_exception_handler,
    ValidationError: pydantic_validation_exception_handler,
    LeetCodeAPIError: leetcode_api_exception_handler,
    CustomValidationError: custom_validation_exception_handler,
    RateLimitError: rate_limit_exception_handler,
    CacheError: cache_exception_handler,
    UserNotFoundError: user_not_found_exception_handler,
    ProblemNotFoundError: problem_not_found_exception_handler,
    ContestNotFoundError: contest_not_found_exception_handler,
    NetworkTimeoutError: network_timeout_exception_handler,
    DataProcessingError: data_processing_exception_handler,
    Exception: general_exception_handler,
}