"""
Centralized settings and configuration management for the LeetCode FastAPI application.
"""

from typing import Any, Dict

from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    model_config = ConfigDict(env_file=".env", case_sensitive=True)

    # API Configuration
    API_TITLE: str = "LeetCode API"
    API_VERSION: str = "2.0.0"
    DEBUG: bool = False

    # Feature Toggles
    ENABLE_CACHING: bool = True
    ENABLE_RATE_LIMITING: bool = True
    ENABLE_GRAPHQL: bool = True

    # Cache Settings
    CACHE_TTL: int = 300  # 5 minutes
    CACHE_BACKEND: str = "memory"

    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 120
    RATE_LIMIT_WINDOW: int = 3600  # 1 hour

    # LeetCode API
    LEETCODE_GRAPHQL_URL: str = "https://leetcode.com/graphql"
    LEETCODE_REFERER: str = "https://leetcode.com"

    # Response Messages
    ERROR_MESSAGES: Dict[str, str] = {
        "MISSING_USERNAME": "Missing or invalid username parameter",
        "MISSING_TITLE_SLUG": "Missing or invalid titleSlug parameter",
        "MISSING_REQUIRED_PARAMETER": "Missing required parameter",
        "INVALID_PARAMETER_VALUE": "Invalid parameter value provided",
        "RATE_LIMIT_EXCEEDED": "Too many requests from this IP, try again in 1 hour",
        "LEETCODE_API_ERROR": "Error communicating with LeetCode API",
        "LEETCODE_API_UNAVAILABLE": "LeetCode API is currently unavailable",
        "NETWORK_TIMEOUT": "Request timed out while communicating with LeetCode API",
        "VALIDATION_ERROR": "Invalid input parameters",
        "USER_NOT_FOUND": "User not found",
        "PROBLEM_NOT_FOUND": "Problem not found",
        "CONTEST_NOT_FOUND": "Contest not found",
        "NOT_FOUND": "Endpoint not found",
        "INTERNAL_ERROR": "Internal server error",
        "SERVICE_UNAVAILABLE": "Service temporarily unavailable",
        "CACHE_ERROR": "Error accessing cache",
        "DATA_PROCESSING_ERROR": "Error processing data",
        "AUTHENTICATION_ERROR": "Authentication failed",
        "AUTHORIZATION_ERROR": "Access denied",
        "MALFORMED_REQUEST": "Request format is invalid",
        "UNSUPPORTED_OPERATION": "Operation not supported",
        "FEATURE_DISABLED": "Feature is not enabled",
    }

    # Response Codes
    RESPONSE_CODES: Dict[str, int] = {
        "SUCCESS": 200,
        "CREATED": 201,
        "ACCEPTED": 202,
        "NO_CONTENT": 204,
        "BAD_REQUEST": 400,
        "UNAUTHORIZED": 401,
        "FORBIDDEN": 403,
        "NOT_FOUND": 404,
        "METHOD_NOT_ALLOWED": 405,
        "CONFLICT": 409,
        "UNPROCESSABLE_ENTITY": 422,
        "RATE_LIMITED": 429,
        "SERVER_ERROR": 500,
        "NOT_IMPLEMENTED": 501,
        "BAD_GATEWAY": 502,
        "SERVICE_UNAVAILABLE": 503,
        "GATEWAY_TIMEOUT": 504,
    }


settings = Settings()
