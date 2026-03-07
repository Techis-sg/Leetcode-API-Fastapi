"""Custom exceptions for the LeetCode API."""

from typing import Optional, Dict, Any


class BaseAppException(Exception):
    """Base exception class for all application exceptions."""
    
    def __init__(
        self, 
        message: str, 
        status_code: int = 500,
        error_code: str = "INTERNAL_ERROR",
        context: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.context = context or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert exception to dictionary for logging and serialization.
        
        Returns:
            Dictionary containing exception details
        """
        return {
            "error_code": self.error_code,
            "message": self.message,
            "status_code": self.status_code,
            "context": self.context,
            "exception_type": self.__class__.__name__
        }


class LeetCodeAPIError(BaseAppException):
    """Exception raised when there's an error communicating with LeetCode API."""
    
    def __init__(
        self, 
        message: str, 
        status_code: Optional[int] = 502,
        details: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            status_code=status_code,
            error_code="LEETCODE_API_ERROR",
            context=context or {}
        )
        self.details = details or {}
        if self.details:
            self.context["details"] = self.details


class ValidationError(BaseAppException):
    """Exception raised when data validation fails."""
    
    def __init__(
        self, 
        message: str, 
        field: Optional[str] = None, 
        value: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None
    ):
        ctx = context or {}
        if field:
            ctx["field"] = field
        if value is not None:
            ctx["value"] = value
        
        super().__init__(
            message=message,
            status_code=422,
            error_code="VALIDATION_ERROR",
            context=ctx
        )
        self.field = field
        self.value = value


class RateLimitError(BaseAppException):
    """Exception raised when rate limit is exceeded."""
    
    def __init__(
        self, 
        message: str, 
        retry_after: Optional[int] = None, 
        limit: Optional[int] = None,
        context: Optional[Dict[str, Any]] = None
    ):
        ctx = context or {}
        if retry_after:
            ctx["retry_after"] = retry_after
        if limit:
            ctx["limit"] = limit
        
        super().__init__(
            message=message,
            status_code=429,
            error_code="RATE_LIMIT_EXCEEDED",
            context=ctx
        )
        self.retry_after = retry_after
        self.limit = limit


class CacheError(BaseAppException):
    """Exception raised when there's an error with caching operations."""
    
    def __init__(
        self, 
        message: str, 
        operation: Optional[str] = None, 
        key: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ):
        ctx = context or {}
        if operation:
            ctx["operation"] = operation
        if key:
            ctx["key"] = key
        
        super().__init__(
            message=message,
            status_code=500,
            error_code="CACHE_ERROR",
            context=ctx
        )
        self.operation = operation
        self.key = key


class UserNotFoundError(BaseAppException):
    """Exception raised when a user is not found."""
    
    def __init__(self, username: str, context: Optional[Dict[str, Any]] = None):
        ctx = context or {}
        ctx["username"] = username
        
        super().__init__(
            message=f"User '{username}' not found",
            status_code=404,
            error_code="USER_NOT_FOUND",
            context=ctx
        )
        self.username = username


class ProblemNotFoundError(BaseAppException):
    """Exception raised when a problem is not found."""
    
    def __init__(self, identifier: str, context: Optional[Dict[str, Any]] = None):
        ctx = context or {}
        ctx["identifier"] = identifier
        
        super().__init__(
            message=f"Problem '{identifier}' not found",
            status_code=404,
            error_code="PROBLEM_NOT_FOUND",
            context=ctx
        )
        self.identifier = identifier


class ContestNotFoundError(BaseAppException):
    """Exception raised when a contest is not found."""
    
    def __init__(self, identifier: str, context: Optional[Dict[str, Any]] = None):
        ctx = context or {}
        ctx["identifier"] = identifier
        
        super().__init__(
            message=f"Contest '{identifier}' not found",
            status_code=404,
            error_code="CONTEST_NOT_FOUND",
            context=ctx
        )
        self.identifier = identifier


class NetworkTimeoutError(BaseAppException):
    """Exception raised when network requests timeout."""
    
    def __init__(
        self, 
        message: str, 
        timeout_duration: Optional[float] = None,
        context: Optional[Dict[str, Any]] = None
    ):
        ctx = context or {}
        if timeout_duration:
            ctx["timeout_duration"] = timeout_duration
        
        super().__init__(
            message=message,
            status_code=504,
            error_code="NETWORK_TIMEOUT",
            context=ctx
        )
        self.timeout_duration = timeout_duration


class DataProcessingError(BaseAppException):
    """Exception raised when there's an error processing data."""
    
    def __init__(
        self, 
        message: str, 
        data_type: Optional[str] = None,
        operation: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ):
        ctx = context or {}
        if data_type:
            ctx["data_type"] = data_type
        if operation:
            ctx["operation"] = operation
        
        super().__init__(
            message=message,
            status_code=500,
            error_code="DATA_PROCESSING_ERROR",
            context=ctx
        )
        self.data_type = data_type
        self.operation = operation