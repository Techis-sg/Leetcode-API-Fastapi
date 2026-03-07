# Exception Handling Documentation

## Overview

The LeetCode FastAPI application implements comprehensive exception handling with:
- Hierarchical custom exception classes
- Full traceback capture and logging
- Context-aware error responses
- Sanitized error messages in production
- Request tracing integration
- Distinction between client (4xx) and server (5xx) errors

## Exception Hierarchy

All custom exceptions inherit from `BaseAppException`:

```
BaseAppException
├── LeetCodeAPIError          # External API communication errors
├── ValidationError           # Data validation failures
├── RateLimitError           # Rate limit exceeded
├── CacheError               # Cache operation failures
├── UserNotFoundError        # User not found (404)
├── ProblemNotFoundError     # Problem not found (404)
├── ContestNotFoundError     # Contest not found (404)
├── NetworkTimeoutError      # Network timeout (504)
└── DataProcessingError      # Data transformation errors
```

## BaseAppException

All custom exceptions include:
- `message`: Human-readable error message
- `status_code`: HTTP status code (default: 500)
- `error_code`: Machine-readable error code
- `context`: Dictionary of contextual information
- `to_dict()`: Method for serialization

### Example

```python
from app.models.exceptions import BaseAppException

class CustomError(BaseAppException):
    def __init__(self, message: str, context: dict = None):
        super().__init__(
            message=message,
            status_code=400,
            error_code="CUSTOM_ERROR",
            context=context or {}
        )
```

## Using Exceptions

### Raising Exceptions with Context

```python
from app.models.exceptions import UserNotFoundError, DataProcessingError

# Simple exception
raise UserNotFoundError(username="john")

# Exception with additional context
raise DataProcessingError(
    message="Failed to parse user data",
    data_type="user_profile",
    operation="json_parse",
    context={
        "request_id": "abc-123",
        "username": "john",
        "field": "badges"
    }
)
```

### In Route Handlers

```python
from fastapi import Request
from app.models.exceptions import LeetCodeAPIError, UserNotFoundError

@router.get("/user/{username}")
async def get_user(request: Request, username: str):
    request_id = getattr(request.state, "request_id", "unknown")
    
    try:
        user_data = await service.get_user(username)
        return {"data": user_data}
    except UserNotFoundError as e:
        # Add context before re-raising
        e.context["request_id"] = request_id
        e.context["endpoint"] = "/user/{username}"
        raise
    except LeetCodeAPIError as e:
        # Add context before re-raising
        e.context["request_id"] = request_id
        e.context["username"] = username
        raise
```

### In Service Functions

```python
from app.models.exceptions import DataProcessingError

async def process_user_data(data: dict) -> dict:
    try:
        # Data transformation logic
        return {
            "username": data["username"],
            "rating": data["profile"]["rating"]
        }
    except (KeyError, TypeError) as e:
        raise DataProcessingError(
            message=f"Failed to process user data: {str(e)}",
            data_type="user_profile",
            operation="transform",
            context={"raw_data_keys": list(data.keys())}
        )
```

## Exception Handlers

Global exception handlers automatically:
1. Capture full traceback
2. Extract request context (request_id, method, path, client_ip)
3. Log exception with context and traceback
4. Return sanitized error response

### Traceback Capture

```python
# Automatic traceback capture in exception handlers
def _log_exception_with_traceback(exc: Exception, request: Request):
    # Extract request context
    context = {
        "request_id": request.state.request_id,
        "method": request.method,
        "path": request.url.path,
        "client_ip": request.client.host
    }
    
    # Capture full traceback
    tb = traceback.format_exception(type(exc), exc, exc.__traceback__)
    traceback_str = "".join(tb)
    
    # Log with context
    log_exception(exc=exc, context=context, traceback_str=traceback_str)
```

## Error Response Formats

### Production Mode (DEBUG=false)

Client errors (4xx) show details:
```json
{
  "success": false,
  "error": {
    "code": "USER_NOT_FOUND",
    "message": "User 'john' not found"
  },
  "timestamp": "2026-03-07T10:30:45.123Z"
}
```

Server errors (5xx) are sanitized:
```json
{
  "success": false,
  "error": {
    "code": "INTERNAL_ERROR",
    "message": "An unexpected error occurred"
  },
  "timestamp": "2026-03-07T10:30:45.123Z"
}
```

### Debug Mode (DEBUG=true)

Server errors include details:
```json
{
  "success": false,
  "error": {
    "code": "DATA_PROCESSING_ERROR",
    "message": "Failed to parse user data: KeyError 'badges'"
  },
  "timestamp": "2026-03-07T10:30:45.123Z"
}
```

## Exception Types

### LeetCodeAPIError

Raised when external LeetCode API communication fails.

```python
from app.models.exceptions import LeetCodeAPIError

raise LeetCodeAPIError(
    message="Failed to fetch user data from LeetCode",
    status_code=502,
    details={"api_response": "timeout"},
    context={"username": "john", "request_id": "abc-123"}
)
```

**Status Code**: 502 (Bad Gateway)  
**Error Code**: `LEETCODE_API_ERROR`

### ValidationError

Raised when data validation fails.

```python
from app.models.exceptions import ValidationError

raise ValidationError(
    message="Invalid username format",
    field="username",
    value="john@123",
    context={"request_id": "abc-123"}
)
```

**Status Code**: 422 (Unprocessable Entity)  
**Error Code**: `VALIDATION_ERROR`

### RateLimitError

Raised when rate limit is exceeded.

```python
from app.models.exceptions import RateLimitError

raise RateLimitError(
    message="Rate limit exceeded",
    retry_after=3600,
    limit=120,
    context={"client_ip": "192.168.1.1"}
)
```

**Status Code**: 429 (Too Many Requests)  
**Error Code**: `RATE_LIMIT_EXCEEDED`

### CacheError

Raised when cache operations fail.

```python
from app.models.exceptions import CacheError

raise CacheError(
    message="Failed to retrieve from cache",
    operation="get",
    key="user_profile_john",
    context={"request_id": "abc-123"}
)
```

**Status Code**: 500 (Internal Server Error)  
**Error Code**: `CACHE_ERROR`

### UserNotFoundError

Raised when a user is not found.

```python
from app.models.exceptions import UserNotFoundError

raise UserNotFoundError(
    username="john",
    context={"request_id": "abc-123"}
)
```

**Status Code**: 404 (Not Found)  
**Error Code**: `USER_NOT_FOUND`

### ProblemNotFoundError

Raised when a problem is not found.

```python
from app.models.exceptions import ProblemNotFoundError

raise ProblemNotFoundError(
    identifier="two-sum",
    context={"request_id": "abc-123"}
)
```

**Status Code**: 404 (Not Found)  
**Error Code**: `PROBLEM_NOT_FOUND`

### ContestNotFoundError

Raised when a contest is not found.

```python
from app.models.exceptions import ContestNotFoundError

raise ContestNotFoundError(
    identifier="weekly-contest-123",
    context={"request_id": "abc-123"}
)
```

**Status Code**: 404 (Not Found)  
**Error Code**: `CONTEST_NOT_FOUND`

### NetworkTimeoutError

Raised when network requests timeout.

```python
from app.models.exceptions import NetworkTimeoutError

raise NetworkTimeoutError(
    message="Request to LeetCode API timed out",
    timeout_duration=30.0,
    context={"request_id": "abc-123", "endpoint": "/graphql"}
)
```

**Status Code**: 504 (Gateway Timeout)  
**Error Code**: `NETWORK_TIMEOUT`

### DataProcessingError

Raised when data transformation or processing fails.

```python
from app.models.exceptions import DataProcessingError

raise DataProcessingError(
    message="Failed to transform user data",
    data_type="user_profile",
    operation="format_badges",
    context={"request_id": "abc-123", "username": "john"}
)
```

**Status Code**: 500 (Internal Server Error)  
**Error Code**: `DATA_PROCESSING_ERROR`

## Configuration

### Environment Variables

```bash
# Capture full traceback for exceptions
CAPTURE_TRACEBACK=true

# Log exception context (request_id, endpoint, etc.)
LOG_EXCEPTION_CONTEXT=true

# Show detailed errors in responses (development only)
DEBUG=false
```

### Development Settings

```bash
CAPTURE_TRACEBACK=true
LOG_EXCEPTION_CONTEXT=true
DEBUG=true
```

### Production Settings

```bash
CAPTURE_TRACEBACK=true
LOG_EXCEPTION_CONTEXT=true
DEBUG=false  # CRITICAL: Never enable in production
```

## Logged Information

When an exception occurs, the following is logged:

### Request Context
- `request_id`: Unique request identifier
- `method`: HTTP method (GET, POST, etc.)
- `path`: Request path
- `query_params`: Query parameters
- `client_ip`: Client IP address
- `user_agent`: User agent string

### Exception Details
- `exception_type`: Exception class name
- `error_code`: Machine-readable error code
- `message`: Human-readable error message
- `status_code`: HTTP status code

### Traceback
- Full Python traceback
- File names and line numbers
- Function call stack

### Example Log Entry

```
2026-03-07 10:30:45.456 | ERROR | app.core.error_handlers:85 | Exception occurred
request_id=abc-123
method=GET
path=/user/john
client_ip=192.168.1.1
exception_type=UserNotFoundError
error_code=USER_NOT_FOUND
message=User 'john' not found
status_code=404

Traceback (most recent call last):
  File "app/services/user_service.py", line 45, in get_user_profile
    user_data = await self.client.execute_query(...)
  File "app/clients/leetcode_client.py", line 78, in execute_query
    raise UserNotFoundError(username=username)
UserNotFoundError: User 'john' not found
```

## Best Practices

### 1. Always Add Context

```python
# Bad
raise UserNotFoundError(username="john")

# Good
raise UserNotFoundError(
    username="john",
    context={
        "request_id": request_id,
        "endpoint": "/user/{username}",
        "search_method": "graphql_query"
    }
)
```

### 2. Re-raise with Context

```python
# In route handlers
try:
    result = await service.operation()
except CustomException as e:
    e.context["request_id"] = request_id
    e.context["endpoint"] = "/api/endpoint"
    raise  # Re-raise with added context
```

### 3. Wrap Data Processing

```python
# Wrap data transformation in try-catch
try:
    formatted_data = formatter.format(raw_data)
except (KeyError, TypeError, AttributeError) as e:
    raise DataProcessingError(
        message=f"Failed to format data: {str(e)}",
        data_type="user_profile",
        operation="format",
        context={"raw_data_keys": list(raw_data.keys())}
    )
```

### 4. Use Specific Exceptions

```python
# Bad - generic exception
raise Exception("User not found")

# Good - specific exception
raise UserNotFoundError(username="john")
```

### 5. Never Expose Internals in Production

```python
# Handled automatically by exception handlers
# Production: "An unexpected error occurred"
# Debug: "KeyError: 'badges' in user_data at line 45"
```

## Troubleshooting

### Exceptions not being logged
- Check `CAPTURE_TRACEBACK=true` is set
- Verify `LOG_EXCEPTION_CONTEXT=true` is set
- Ensure exception handlers are registered in `app/main.py`

### Missing request_id in exception logs
- Verify `LoggingMiddleware` is registered
- Check middleware is registered before route handlers
- Ensure `request.state.request_id` is being set

### Internal details exposed in production
- Set `DEBUG=false` in production
- Never set `DEBUG=true` in production
- Review error response format

### Traceback not captured
- Set `CAPTURE_TRACEBACK=true`
- Check exception handler is calling `_log_exception_with_traceback`
- Verify `log_exception()` is being called

## Related Documentation

- [Logging](./LOGGING.md)
- [API Documentation](./API_DOCUMENTATION.md)
- [Deployment Guide](../DEPLOYMENT.md)
