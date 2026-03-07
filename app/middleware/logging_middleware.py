"""
HTTP Logging Middleware for FastAPI.

This middleware logs all incoming HTTP requests and outgoing responses with:
- Unique request_id for tracing
- Request details (method, path, query params, client IP, user agent)
- Response details (status code, duration)
- Sensitive data filtering (Authorization headers, passwords, tokens)
- Request body logging for non-GET requests (with size limits)

Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6
"""

import time
import uuid
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logging import logger
from app.core.settings import settings


class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware that logs all HTTP requests and responses.
    
    Features:
    - Assigns unique request_id to each request
    - Logs request method, path, query params, client IP, user agent
    - Logs response status code and duration
    - Filters sensitive data (Authorization headers, passwords, tokens)
    - Includes request bodies for non-GET requests (with size limits)
    - Adds X-Request-ID header to responses
    - Configurable verbosity for different environments
    """
    
    # Sensitive headers to mask in logs
    SENSITIVE_HEADERS = {"authorization", "cookie", "x-api-key"}
    
    # Sensitive query parameters to mask in logs
    SENSITIVE_PARAMS = {"password", "token", "secret", "api_key"}
    
    # Maximum size of request body to log (in characters)
    MAX_BODY_LOG_SIZE = 1000
    
    def __init__(self, app):
        """Initialize middleware with configurable log level."""
        super().__init__(app)
        # Get middleware log level from settings
        self.log_level = settings.MIDDLEWARE_LOG_LEVEL.upper()
        self._validate_log_level()
    
    def _validate_log_level(self):
        """Validate that the configured log level is valid."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self.log_level not in valid_levels:
            logger.warning(
                f"Invalid MIDDLEWARE_LOG_LEVEL '{self.log_level}', defaulting to INFO"
            )
            self.log_level = "INFO"
    
    def _should_log(self, level: str) -> bool:
        """
        Determine if a message at the given level should be logged.
        
        Args:
            level: The log level to check (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        
        Returns:
            True if the message should be logged, False otherwise
        """
        level_hierarchy = {
            "DEBUG": 0,
            "INFO": 1,
            "WARNING": 2,
            "ERROR": 3,
            "CRITICAL": 4
        }
        
        configured_level = level_hierarchy.get(self.log_level, 1)
        message_level = level_hierarchy.get(level.upper(), 1)
        
        return message_level >= configured_level
    
    async def dispatch(
        self, 
        request: Request, 
        call_next: Callable
    ) -> Response:
        """
        Process HTTP request and response with logging.
        
        Args:
            request: The incoming HTTP request
            call_next: The next middleware or route handler
        
        Returns:
            The HTTP response
        """
        # Generate unique request ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Record start time
        start_time = time.time()
        
        # Sanitize headers (mask sensitive values)
        headers = {
            k: v if k.lower() not in self.SENSITIVE_HEADERS else "***"
            for k, v in request.headers.items()
        }
        
        # Sanitize query params (mask sensitive values)
        query_params = {
            k: v if k.lower() not in self.SENSITIVE_PARAMS else "***"
            for k, v in request.query_params.items()
        }
        
        # Log request start (only if INFO or lower is enabled)
        if self._should_log("INFO"):
            logger.info(
                f"Request started",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                query_params=query_params,
                client_ip=request.client.host if request.client else "unknown",
                user_agent=headers.get("user-agent", "unknown"),
            )
        
        # Log request body for non-GET requests (only if DEBUG is enabled)
        if request.method != "GET" and settings.LOG_REQUEST_BODY and self._should_log("DEBUG"):
            try:
                body = await request.body()
                if body and len(body) <= self.MAX_BODY_LOG_SIZE:
                    logger.debug(
                        f"Request body",
                        request_id=request_id,
                        body=body.decode("utf-8", errors="ignore")
                    )
                elif body and len(body) > self.MAX_BODY_LOG_SIZE:
                    logger.debug(
                        f"Request body (truncated)",
                        request_id=request_id,
                        body=body[:self.MAX_BODY_LOG_SIZE].decode("utf-8", errors="ignore"),
                        body_size=len(body)
                    )
            except Exception:
                # Don't fail request if body logging fails
                pass
        
        # Process request
        try:
            response = await call_next(request)
        except Exception as e:
            # Log request failure
            duration = time.time() - start_time
            logger.error(
                f"Request failed",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                duration=f"{duration:.3f}s",
                exception=str(e)
            )
            raise
        
        # Calculate request duration
        duration = time.time() - start_time
        
        # Log request completion (only if INFO or lower is enabled)
        if self._should_log("INFO"):
            logger.info(
                f"Request completed",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                status_code=response.status_code,
                duration=f"{duration:.3f}s"
            )
        
        # Add request_id to response headers
        response.headers["X-Request-ID"] = request_id
        
        return response
