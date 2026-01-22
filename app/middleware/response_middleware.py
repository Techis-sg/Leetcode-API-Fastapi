"""
Centralized response middleware for consistent API response formatting.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Optional

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.settings import settings
from app.models.responses import APIResponse, ErrorResponse

# Configure logger
logger = logging.getLogger(__name__)


class ResponseMiddleware(BaseHTTPMiddleware):
    """
    Centralized response middleware that handles all API responses and provides
    consistent formatting, logging, and error handling capabilities.
    """

    async def dispatch(self, request: Request, call_next) -> Response:
        """
        Process the request and response, adding logging and consistent formatting.
        
        Args:
            request: The incoming HTTP request
            call_next: The next middleware or endpoint handler
            
        Returns:
            Response: The processed HTTP response
        """
        # Log incoming request
        start_time = datetime.now(timezone.utc)
        logger.info(
            f"Incoming request: {request.method} {request.url.path} "
            f"from {request.client.host if request.client else 'unknown'}"
        )
        
        try:
            # Process the request
            response = await call_next(request)
            
            # Log response
            duration = (datetime.now(timezone.utc) - start_time).total_seconds()
            logger.info(
                f"Response: {response.status_code} for {request.method} "
                f"{request.url.path} in {duration:.3f}s"
            )
            
            return response
            
        except Exception as e:
            # Log error and return standardized error response
            duration = (datetime.now(timezone.utc) - start_time).total_seconds()
            logger.error(
                f"Unhandled error in {request.method} {request.url.path} "
                f"after {duration:.3f}s: {str(e)}"
            )
            
            return self.error_response(
                error_key="INTERNAL_ERROR",
                details=str(e) if settings.DEBUG else None,
                status_code=settings.RESPONSE_CODES["SERVER_ERROR"]
            )

    @staticmethod
    def success_response(
        data: Any, 
        message: str = "Success",
        status_code: Optional[int] = None
    ) -> JSONResponse:
        """
        Create a standardized success response.
        
        Args:
            data: The response data
            message: Success message (default: "Success")
            status_code: HTTP status code (default: 200)
            
        Returns:
            JSONResponse: Formatted success response
        """
        response_data = APIResponse(
            success=True,
            message=message,
            data=data,
            timestamp=datetime.now(timezone.utc)
        )
        
        code = status_code or settings.RESPONSE_CODES["SUCCESS"]
        
        logger.debug(f"Success response created with status {code}")
        
        return JSONResponse(
            content=response_data.model_dump(mode='json'),
            status_code=code
        )

    @staticmethod
    def error_response(
        error_key: str,
        details: Optional[str] = None,
        status_code: Optional[int] = None,
        custom_message: Optional[str] = None
    ) -> JSONResponse:
        """
        Create a standardized error response.
        
        Args:
            error_key: Key from settings.ERROR_MESSAGES
            details: Additional error details (optional)
            status_code: HTTP status code (optional, defaults based on error_key)
            custom_message: Override the default error message (optional)
            
        Returns:
            JSONResponse: Formatted error response
        """
        # Get message from settings or use custom message
        message = custom_message or settings.ERROR_MESSAGES.get(
            error_key, 
            "Unknown error occurred"
        )
        
        # Determine status code based on error key if not provided
        if status_code is None:
            status_code = _get_default_status_code(error_key)
        
        response_data = ErrorResponse(
            success=False,
            message=message,
            error_code=error_key,
            details=details,
            timestamp=datetime.now(timezone.utc)
        )
        
        logger.warning(
            f"Error response created: {error_key} - {message} "
            f"(status: {status_code})"
        )
        
        return JSONResponse(
            content=response_data.model_dump(mode='json'),
            status_code=status_code
        )

    @staticmethod
    def validation_error_response(
        validation_errors: list,
        details: Optional[str] = None
    ) -> JSONResponse:
        """
        Create a standardized validation error response.
        
        Args:
            validation_errors: List of validation errors from Pydantic
            details: Additional error details (optional)
            
        Returns:
            JSONResponse: Formatted validation error response
        """
        # Format validation errors for better readability
        formatted_errors = []
        for error in validation_errors:
            # Handle cases where 'loc' might not be iterable
            loc = error.get("loc", [])
            if not isinstance(loc, (list, tuple)):
                # Convert non-iterable loc to a list
                loc = [loc] if loc is not None else []
            
            field = " -> ".join(str(loc_item) for loc_item in loc)
            message = error.get("msg", "Invalid value")
            formatted_errors.append(f"{field}: {message}")
        
        error_details = "; ".join(formatted_errors)
        if details:
            error_details = f"{details}. Validation errors: {error_details}"
        
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=error_details,
            status_code=settings.RESPONSE_CODES["BAD_REQUEST"]
        )


def _get_default_status_code(error_key: str) -> int:
    """
    Get the default HTTP status code for a given error key.
    
    Args:
        error_key: The error key from settings.ERROR_MESSAGES
        
    Returns:
        int: Appropriate HTTP status code
    """
    error_status_mapping = {
        "MISSING_USERNAME": settings.RESPONSE_CODES["BAD_REQUEST"],
        "MISSING_TITLE_SLUG": settings.RESPONSE_CODES["BAD_REQUEST"],
        "MISSING_REQUIRED_PARAMETER": settings.RESPONSE_CODES["BAD_REQUEST"],
        "INVALID_PARAMETER_VALUE": settings.RESPONSE_CODES["BAD_REQUEST"],
        "VALIDATION_ERROR": settings.RESPONSE_CODES["BAD_REQUEST"],
        "MALFORMED_REQUEST": settings.RESPONSE_CODES["BAD_REQUEST"],
        "USER_NOT_FOUND": settings.RESPONSE_CODES["NOT_FOUND"],
        "PROBLEM_NOT_FOUND": settings.RESPONSE_CODES["NOT_FOUND"],
        "CONTEST_NOT_FOUND": settings.RESPONSE_CODES["NOT_FOUND"],
        "NOT_FOUND": settings.RESPONSE_CODES["NOT_FOUND"],
        "AUTHENTICATION_ERROR": settings.RESPONSE_CODES["UNAUTHORIZED"],
        "AUTHORIZATION_ERROR": settings.RESPONSE_CODES["FORBIDDEN"],
        "METHOD_NOT_ALLOWED": settings.RESPONSE_CODES["METHOD_NOT_ALLOWED"],
        "CONFLICT": settings.RESPONSE_CODES["CONFLICT"],
        "UNPROCESSABLE_ENTITY": settings.RESPONSE_CODES["UNPROCESSABLE_ENTITY"],
        "RATE_LIMIT_EXCEEDED": settings.RESPONSE_CODES["RATE_LIMITED"],
        "LEETCODE_API_ERROR": settings.RESPONSE_CODES["SERVICE_UNAVAILABLE"],
        "LEETCODE_API_UNAVAILABLE": settings.RESPONSE_CODES["SERVICE_UNAVAILABLE"],
        "NETWORK_TIMEOUT": settings.RESPONSE_CODES["GATEWAY_TIMEOUT"],
        "SERVICE_UNAVAILABLE": settings.RESPONSE_CODES["SERVICE_UNAVAILABLE"],
        "CACHE_ERROR": settings.RESPONSE_CODES["SERVER_ERROR"],
        "DATA_PROCESSING_ERROR": settings.RESPONSE_CODES["SERVER_ERROR"],
        "INTERNAL_ERROR": settings.RESPONSE_CODES["SERVER_ERROR"],
        "NOT_IMPLEMENTED": settings.RESPONSE_CODES["NOT_IMPLEMENTED"],
        "BAD_GATEWAY": settings.RESPONSE_CODES["BAD_GATEWAY"],
        "UNSUPPORTED_OPERATION": settings.RESPONSE_CODES["NOT_IMPLEMENTED"],
    }
    
    return error_status_mapping.get(
        error_key, 
        settings.RESPONSE_CODES["SERVER_ERROR"]
    )