# Logging Documentation

## Overview

The LeetCode FastAPI application uses [Loguru](https://github.com/Delgan/loguru) for comprehensive logging with support for:
- Colorized console output for development
- Plain text file logging for production
- Automatic log rotation and retention
- Request tracing with unique request IDs
- Sensitive data filtering
- Full exception traceback capture

## Configuration

All logging configuration is managed through environment variables in `.env`:

### Core Logging Settings

```bash
# Log Level - Controls minimum severity level
# Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL=INFO

# Enable/disable file logging
LOG_TO_FILE=true

# Log rotation - when to create new log files
# Options: "1 day", "1 week", "100 MB", "500 MB"
LOG_ROTATION="1 day"

# Log retention - how long to keep old logs
# Options: "7 days", "30 days", "90 days"
LOG_RETENTION="30 days"

# Log compression format for rotated files
# Options: "zip", "gz", "bz2", or "" (no compression)
LOG_COMPRESSION="zip"

# Directory for log files (relative to project root)
LOG_DIR="logs"
```

### Middleware Logging Settings

```bash
# Middleware log level - controls HTTP request/response logging verbosity
# Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
MIDDLEWARE_LOG_LEVEL=INFO

# Log request bodies for non-GET requests
LOG_REQUEST_BODY=true

# Log response bodies (can be very verbose)
LOG_RESPONSE_BODY=false

# Maximum characters to log from request/response bodies
MAX_BODY_LOG_SIZE=1000

# Log sensitive headers (NEVER enable in production)
LOG_SENSITIVE_HEADERS=false
```

### Exception Handling Settings

```bash
# Capture full traceback for exceptions
CAPTURE_TRACEBACK=true

# Log exception context (request_id, endpoint, etc.)
LOG_EXCEPTION_CONTEXT=true

# Show detailed errors in responses (development only)
DEBUG=false
```

## Log Format

### Console Output (Development)
Colorized output with timestamp, level, and message:
```
2026-03-07 10:30:45.123 | INFO     | Request started | request_id=abc-123 method=GET path=/user/john
2026-03-07 10:30:45.456 | INFO     | Request completed | request_id=abc-123 status_code=200 duration=0.333s
```

### File Output (Production)
Plain text format in `logs/app.log`:
```
2026-03-07 10:30:45.123 | INFO | app.middleware.logging_middleware:120 | Request started | request_id=abc-123 method=GET path=/user/john client_ip=192.168.1.1
2026-03-07 10:30:45.456 | INFO | app.middleware.logging_middleware:180 | Request completed | request_id=abc-123 status_code=200 duration=0.333s
```

## Usage in Application Code

### Basic Logging

```python
from app.core.logging import logger

# Simple log messages
logger.info("User profile fetched successfully")
logger.warning("Cache miss for key: user_123")
logger.error("Failed to connect to external API")
```

### Structured Logging with Context

```python
from app.core.logging import logger

# Add structured context to logs
logger.info(
    "User profile fetched",
    username="john",
    request_id="abc-123",
    duration_ms=250
)
```

### Helper Functions

```python
from app.core.logging import log_info, log_error, log_warning, log_debug, log_exception

# Convenience functions
log_info("Operation completed", user_id=123)
log_error("Database connection failed", error_code="DB_001")
log_warning("Rate limit approaching", remaining=10)
log_debug("Cache hit", key="user_profile_john")

# Exception logging with full traceback
try:
    risky_operation()
except Exception as e:
    log_exception(
        exc=e,
        context={"operation": "risky_operation", "user_id": 123},
        traceback_str=traceback.format_exc()
    )
```

## Request Tracing

Every HTTP request is assigned a unique `request_id` for tracing:

### In Route Handlers

```python
from fastapi import Request

@router.get("/user/{username}")
async def get_user(request: Request, username: str):
    request_id = getattr(request.state, "request_id", "unknown")
    logger.info(f"Fetching user: {username}", request_id=request_id)
    # ... rest of handler
```

### In Response Headers

The `request_id` is automatically added to response headers:
```
X-Request-ID: abc-123-def-456
```

### Tracing Across Logs

All logs for a single request share the same `request_id`:
```
2026-03-07 10:30:45.123 | INFO | Request started | request_id=abc-123
2026-03-07 10:30:45.200 | INFO | Fetching user: john | request_id=abc-123
2026-03-07 10:30:45.300 | INFO | Cache hit | request_id=abc-123
2026-03-07 10:30:45.456 | INFO | Request completed | request_id=abc-123
```

## Sensitive Data Filtering

The logging middleware automatically filters sensitive data:

### Filtered Headers
- `Authorization` → `***`
- `Cookie` → `***`
- `X-API-Key` → `***`

### Filtered Query Parameters
- `password` → `***`
- `token` → `***`
- `secret` → `***`
- `api_key` → `***`

### Example

Request: `GET /user/john?token=secret123&limit=10`

Logged as: `GET /user/john?token=***&limit=10`

## Log Files

### File Structure

```
logs/
├── app.log              # Current log file
├── app.2026-03-06.log.zip  # Rotated and compressed
├── app.2026-03-05.log.zip
└── app.2026-03-04.log.zip
```

### Rotation

Logs are automatically rotated based on `LOG_ROTATION` setting:
- Time-based: `"1 day"`, `"1 week"`
- Size-based: `"100 MB"`, `"500 MB"`

### Retention

Old logs are automatically deleted based on `LOG_RETENTION` setting:
- `"7 days"` - Keep logs for 1 week
- `"30 days"` - Keep logs for 1 month
- `"90 days"` - Keep logs for 3 months

### Compression

Rotated logs are automatically compressed:
- `"zip"` - Good compression, widely supported
- `"gz"` - Better compression, standard on Linux
- `"bz2"` - Best compression, slower

## Middleware Verbosity Levels

Control HTTP request/response logging verbosity with `MIDDLEWARE_LOG_LEVEL`:

### DEBUG
Logs everything including request bodies:
```
Request started | method=POST path=/user body={"username":"john"}
Request completed | status_code=200 duration=0.333s
```

### INFO (Recommended for Development)
Logs all requests and responses:
```
Request started | method=GET path=/user/john
Request completed | status_code=200 duration=0.333s
```

### WARNING
Only logs slow or unusual requests:
```
Slow request | method=GET path=/user/john duration=5.123s
```

### ERROR (Recommended for Production)
Only logs failed requests:
```
Request failed | method=GET path=/user/john status_code=500
```

### CRITICAL
Only logs critical failures.

## Best Practices

### Development
```bash
LOG_LEVEL=DEBUG
MIDDLEWARE_LOG_LEVEL=INFO
LOG_TO_FILE=true
LOG_ROTATION="1 day"
LOG_RETENTION="7 days"
LOG_COMPRESSION="zip"
DEBUG=true
```

### Production
```bash
LOG_LEVEL=INFO
MIDDLEWARE_LOG_LEVEL=ERROR
LOG_TO_FILE=true
LOG_ROTATION="100 MB"
LOG_RETENTION="30 days"
LOG_COMPRESSION="gz"
DEBUG=false
LOG_SENSITIVE_HEADERS=false
```

### Security
- Never set `LOG_SENSITIVE_HEADERS=true` in production
- Never set `DEBUG=true` in production
- Always use `LOG_COMPRESSION` to save disk space
- Set appropriate `LOG_RETENTION` for compliance requirements
- Review logs regularly for security incidents

### Performance
- Use `MIDDLEWARE_LOG_LEVEL=ERROR` in production to reduce log volume
- Set `LOG_REQUEST_BODY=false` in production
- Set `LOG_RESPONSE_BODY=false` always (very verbose)
- Use size-based rotation (`"100 MB"`) for high-traffic applications

## Troubleshooting

### Logs not appearing in files
- Check `LOG_TO_FILE=true` is set
- Verify `logs/` directory exists and is writable
- Check `LOG_LEVEL` is not set too high

### Disk space issues
- Reduce `LOG_RETENTION` period
- Enable `LOG_COMPRESSION`
- Use `MIDDLEWARE_LOG_LEVEL=ERROR` in production
- Set `LOG_REQUEST_BODY=false`

### Missing request_id in logs
- Ensure `LoggingMiddleware` is registered in `app/main.py`
- Check middleware is registered before route handlers
- Verify request.state.request_id is being set

### Sensitive data in logs
- Set `LOG_SENSITIVE_HEADERS=false`
- Review `SENSITIVE_HEADERS` and `SENSITIVE_PARAMS` in middleware
- Add custom filters for application-specific sensitive data

## Related Documentation

- [Exception Handling](./EXCEPTION_HANDLING.md)
- [API Documentation](./API_DOCUMENTATION.md)
- [Deployment Guide](../DEPLOYMENT.md)
