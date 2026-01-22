"""
Comprehensive error handlers for the FastAPI application.
Provides centralized exception handling with consistent error responses.
"""

import logging
from typing import Union

from fastapi import Request, HTTPException
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.settings import settings
from app.middleware.response_middleware import ResponseMiddleware
from app.models.exceptions import (
    LeetCodeAPIError,
    ValidationError as CustomValidationError,
    RateLimitError,
    CacheError,
    UserNotFoundError,
    ProblemNotFoundError,
    ContestNotFoundError,
    NetworkTimeoutError,
)

# Configure logger
logger = logging.getLogger(__name__)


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
    logger.warning(
        f"HTTP exception: {exc.status_code} - {exc.detail} "
        f"for {request.method} {request.url.path}"
    )
    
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
    
    return ResponseMiddleware.error_response(
        error_key=error_key,
        details=str(exc.detail) if exc.detail else None,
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
    logger.warning(
        f"Request validation error for {request.method} {request.url.path}: "
        f"{exc.errors()}"
    )
    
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
    logger.warning(
        f"Pydantic validation error for {request.method} {request.url.path}: "
        f"{exc.errors()}"
    )
    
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
    logger.error(
        f"LeetCode API error for {request.method} {request.url.path}: "
        f"{exc.message}"
    )
    
    # Determine appropriate status code
    status_code = exc.status_code or settings.RESPONSE_CODES["SERVICE_UNAVAILABLE"]
    
    # Choose appropriate error key based on the error details
    if "timeout" in exc.message.lower():
        error_key = "NETWORK_TIMEOUT"
    elif "unavailable" in exc.message.lower() or "down" in exc.message.lower():
        error_key = "LEETCODE_API_UNAVAILABLE"
    else:
        error_key = "LEETCODE_API_ERROR"
    
    return ResponseMiddleware.error_response(
        error_key=error_key,
        details=exc.message,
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
    logger.warning(
        f"Custom validation error for {request.method} {request.url.path}: "
        f"{exc.message}"
    )
    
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
    logger.warning(
        f"Rate limit exceeded for {request.method} {request.url.path} "
        f"from {request.client.host if request.client else 'unknown'}: "
        f"{exc.message}"
    )
    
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
    logger.error(
        f"Cache error for {request.method} {request.url.path}: "
        f"{exc.message}"
    )
    
    details = exc.message
    if exc.operation:
        details = f"Cache {exc.operation} failed: {exc.message}"
    if exc.key:
        details += f" (key: {exc.key})"
    
    # Cache errors shouldn't fail the request, but we log them
    # In production, you might want to continue without cache
    return ResponseMiddleware.error_response(
        error_key="CACHE_ERROR",
        details=details if settings.DEBUG else None,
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
    logger.info(
        f"User not found for {request.method} {request.url.path}: "
        f"username '{exc.username}'"
    )
    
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
    logger.info(
        f"Problem not found for {request.method} {request.url.path}: "
        f"identifier '{exc.identifier}'"
    )
    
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
    logger.info(
        f"Contest not found for {request.method} {request.url.path}: "
        f"identifier '{exc.identifier}'"
    )
    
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
    logger.error(
        f"Network timeout for {request.method} {request.url.path}: "
        f"{exc.message}"
    )
    
    details = exc.message
    if exc.timeout_duration:
        details += f" (timeout: {exc.timeout_duration}s)"
    
    return ResponseMiddleware.error_response(
        error_key="NETWORK_TIMEOUT",
        details=details,
        status_code=settings.RESPONSE_CODES["GATEWAY_TIMEOUT"]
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
    logger.error(
        f"Unhandled exception for {request.method} {request.url.path}: "
        f"{type(exc).__name__}: {str(exc)}",
        exc_info=True
    )
    
    # In production, don't expose internal error details
    details = str(exc) if settings.DEBUG else "An unexpected error occurred"
    
    return ResponseMiddleware.error_response(
        error_key="INTERNAL_ERROR",
        details=details,
        status_code=settings.RESPONSE_CODES["SERVER_ERROR"]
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
    Exception: general_exception_handler,
}