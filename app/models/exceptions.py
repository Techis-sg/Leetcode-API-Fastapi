"""Custom exceptions for the LeetCode API."""

from typing import Optional, Dict, Any


class LeetCodeAPIError(Exception):
    """Exception raised when there's an error communicating with LeetCode API."""
    
    def __init__(self, message: str, status_code: Optional[int] = None, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details or {}


class ValidationError(Exception):
    """Exception raised when data validation fails."""
    
    def __init__(self, message: str, field: Optional[str] = None, value: Optional[Any] = None):
        super().__init__(message)
        self.message = message
        self.field = field
        self.value = value


class RateLimitError(Exception):
    """Exception raised when rate limit is exceeded."""
    
    def __init__(self, message: str, retry_after: Optional[int] = None, limit: Optional[int] = None):
        super().__init__(message)
        self.message = message
        self.retry_after = retry_after
        self.limit = limit


class CacheError(Exception):
    """Exception raised when there's an error with caching operations."""
    
    def __init__(self, message: str, operation: Optional[str] = None, key: Optional[str] = None):
        super().__init__(message)
        self.message = message
        self.operation = operation
        self.key = key


class UserNotFoundError(Exception):
    """Exception raised when a user is not found."""
    
    def __init__(self, username: str):
        self.username = username
        super().__init__(f"User '{username}' not found")


class ProblemNotFoundError(Exception):
    """Exception raised when a problem is not found."""
    
    def __init__(self, identifier: str):
        self.identifier = identifier
        super().__init__(f"Problem '{identifier}' not found")


class ContestNotFoundError(Exception):
    """Exception raised when a contest is not found."""
    
    def __init__(self, identifier: str):
        self.identifier = identifier
        super().__init__(f"Contest '{identifier}' not found")


class NetworkTimeoutError(Exception):
    """Exception raised when network requests timeout."""
    
    def __init__(self, message: str, timeout_duration: Optional[float] = None):
        super().__init__(message)
        self.message = message
        self.timeout_duration = timeout_duration