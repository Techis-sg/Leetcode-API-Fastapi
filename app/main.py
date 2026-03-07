"""
FastAPI application entry point for LeetCode API migration.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from strawberry.fastapi import GraphQLRouter

from app.core.settings import settings
from app.core.logging import setup_logging, get_logger
from app.core.error_handlers import EXCEPTION_HANDLERS
from app.core.openapi_config import custom_openapi_schema
from app.graphql import schema
from app.middleware.response_middleware import ResponseMiddleware
from app.middleware.cache_middleware import CacheMiddleware, get_cache_instance
from app.middleware.rate_limit_middleware import RateLimitMiddleware, get_rate_limit_storage
from app.middleware.logging_middleware import LoggingMiddleware
from app.api.routes.user_routes import router as user_router
from app.api.routes.problem_routes import router as problem_router
from app.api.routes.contest_routes import router as contest_router


# Initialize logging with Loguru
setup_logging(
    log_level=settings.LOG_LEVEL,
    log_to_file=settings.LOG_TO_FILE,
    log_rotation=settings.LOG_ROTATION,
    log_retention=settings.LOG_RETENTION,
    log_compression=settings.LOG_COMPRESSION
)

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown events."""
    # Startup
    logger.info(f"Starting {settings.API_TITLE} v{settings.API_VERSION}")
    logger.info(f"Debug mode: {settings.DEBUG}")
    logger.info(f"GraphQL enabled: {settings.ENABLE_GRAPHQL}")
    logger.info(f"Caching enabled: {settings.ENABLE_CACHING}")
    logger.info(f"Rate limiting enabled: {settings.ENABLE_RATE_LIMITING}")
    
    yield
    
    # Shutdown
    logger.info(f"Shutting down {settings.API_TITLE}")


# Initialize FastAPI application with comprehensive OpenAPI configuration
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    debug=settings.DEBUG,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
    description="""
    ## LeetCode API - Python FastAPI Migration

    A comprehensive REST and GraphQL API for accessing LeetCode data including user profiles, 
    problems, contests, and statistics. This is a Python FastAPI migration of the original 
    TypeScript implementation with full backward compatibility.

    ### Features

    - **User Data**: Get user profiles, badges, submissions, contest rankings, and statistics
    - **Problems**: Access daily problems, problem lists, search, and official solutions  
    - **Contests**: Retrieve contest information, rankings, and statistics
    - **GraphQL**: Full GraphQL interface alongside REST endpoints
    - **Caching**: Built-in response caching for improved performance
    - **Rate Limiting**: IP-based rate limiting to prevent abuse

    ### Authentication

    No authentication required. All endpoints are publicly accessible.

    ### Rate Limits

    - **120 requests per hour** per IP address
    - Rate limit headers included in responses
    - HTTP 429 returned when limits exceeded

    ### Response Format

    All REST endpoints return responses in this format:

    ```json
    {
        "success": true,
        "message": "Success message",
        "data": { ... },
        "timestamp": "2024-01-22T10:30:00Z"
    }
    ```

    Error responses follow this format:

    ```json
    {
        "success": false,
        "message": "Error message",
        "error_code": "ERROR_KEY",
        "details": "Additional details",
        "timestamp": "2024-01-22T10:30:00Z"
    }
    ```

    ### GraphQL

    GraphQL endpoint available at `/graphql` with interactive playground.
    Supports all the same data as REST endpoints with flexible querying.

    ### Migration from TypeScript Version

    This API maintains 100% backward compatibility with the original TypeScript version.
    All endpoint URLs, parameters, and response formats are identical.

    ### Support

    - **Documentation**: Available at `/docs` (Swagger) and `/redoc` (ReDoc)
    - **Health Check**: Available at `/health` for monitoring
    - **GraphQL Playground**: Available at `/graphql` for interactive queries
    """,
    contact={
        "name": "LeetCode API Support",
        "url": "https://github.com/your-repo/leetcode-api",
        "email": "support@example.com"
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT"
    },
    servers=[
        {
            "url": "https://api.example.com",
            "description": "Production server"
        },
        {
            "url": "https://staging-api.example.com", 
            "description": "Staging server"
        },
        {
            "url": "http://localhost:8000",
            "description": "Development server"
        }
    ],
    tags_metadata=[
        {
            "name": "Health",
            "description": "Health check and API status endpoints"
        },
        {
            "name": "Users",
            "description": "User profile, badges, submissions, and statistics endpoints"
        },
        {
            "name": "Problems", 
            "description": "Problem data, daily challenges, search, and solutions endpoints"
        },
        {
            "name": "Contests",
            "description": "Contest information, rankings, and statistics endpoints"
        },
        {
            "name": "GraphQL",
            "description": "GraphQL endpoint for flexible data querying"
        },
        {
            "name": "Fallback",
            "description": "Catch-all endpoint for undefined routes"
        }
    ]
)


# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Add caching middleware (if enabled)
if settings.ENABLE_CACHING:
    app.add_middleware(CacheMiddleware)
    logger.info("Cache middleware enabled")

# Add rate limiting middleware (if enabled)
if settings.ENABLE_RATE_LIMITING:
    app.add_middleware(RateLimitMiddleware)
    logger.info("Rate limiting middleware enabled")

# Add response middleware for centralized response handling
app.add_middleware(ResponseMiddleware)

# Add logging middleware to log all HTTP requests and responses
app.add_middleware(LoggingMiddleware)
logger.info("Logging middleware enabled")

# Register comprehensive exception handlers
for exception_type, handler in EXCEPTION_HANDLERS.items():
    app.add_exception_handler(exception_type, handler)
    logger.debug(f"Registered exception handler for {exception_type.__name__}")

# Health check endpoints (must be registered before user routes to avoid conflicts)
@app.get(
    "/", 
    tags=["Health"],
    summary="API Root Information",
    description="Get basic API information and available endpoints",
    response_description="API information and endpoint list",
    responses={
        200: {
            "description": "API information retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "API is running successfully",
                        "data": {
                            "message": "LeetCode FastAPI is running",
                            "version": "2.0.0",
                            "title": "LeetCode API",
                            "graphql_enabled": True,
                            "endpoints": {
                                "docs": "/docs",
                                "redoc": "/redoc", 
                                "graphql": "/graphql",
                                "health": "/health"
                            }
                        },
                        "timestamp": "2024-01-22T10:30:00Z"
                    }
                }
            }
        }
    }
)
async def root():
    """Root endpoint with basic API information."""
    return ResponseMiddleware.success_response(
        data={
            "message": "LeetCode FastAPI is running",
            "version": settings.API_VERSION,
            "title": settings.API_TITLE,
            "graphql_enabled": settings.ENABLE_GRAPHQL,
            "endpoints": {
                "docs": "/docs",
                "redoc": "/redoc",
                "graphql": "/graphql" if settings.ENABLE_GRAPHQL else None,
                "health": "/health"
            }
        },
        message="API is running successfully"
    )


@app.get(
    "/health", 
    tags=["Health"],
    summary="Health Check",
    description="Detailed health check endpoint for monitoring and load balancers",
    response_description="Service health status and feature availability",
    responses={
        200: {
            "description": "Service is healthy",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Service is healthy",
                        "data": {
                            "status": "healthy",
                            "service": "leetcode-fastapi",
                            "version": "2.0.0",
                            "timestamp": "2024-01-22T10:30:00Z",
                            "features": {
                                "caching": True,
                                "rate_limiting": True,
                                "graphql": True
                            }
                        },
                        "timestamp": "2024-01-22T10:30:00Z"
                    }
                }
            }
        }
    }
)
async def health_check():
    """Detailed health check endpoint for monitoring and load balancers."""
    return ResponseMiddleware.success_response(
        data={
            "status": "healthy",
            "service": "leetcode-fastapi",
            "version": settings.API_VERSION,
            "timestamp": "2024-01-22T10:30:00Z",
            "features": {
                "caching": settings.ENABLE_CACHING,
                "rate_limiting": settings.ENABLE_RATE_LIMITING,
                "graphql": settings.ENABLE_GRAPHQL
            }
        },
        message="Service is healthy"
    )


@app.get(
    "/health/cache",
    tags=["Health"],
    summary="Cache Statistics",
    description="Get cache performance statistics and metrics",
    response_description="Cache statistics including hit rate and entry count"
)
async def cache_stats():
    """Get cache statistics."""
    if not settings.ENABLE_CACHING:
        return ResponseMiddleware.error_response(
            error_key="FEATURE_DISABLED",
            details="Caching is not enabled",
            status_code=settings.RESPONSE_CODES["NOT_IMPLEMENTED"]
        )
    
    cache_instance = get_cache_instance()
    stats = cache_instance.get_stats()
    
    return ResponseMiddleware.success_response(
        data=stats,
        message="Cache statistics retrieved successfully"
    )


@app.get(
    "/health/rate-limits",
    tags=["Health"],
    summary="Rate Limit Statistics",
    description="Get rate limiting statistics and metrics",
    response_description="Rate limiting statistics including request counts and block rate"
)
async def rate_limit_stats():
    """Get rate limiting statistics."""
    if not settings.ENABLE_RATE_LIMITING:
        return ResponseMiddleware.error_response(
            error_key="FEATURE_DISABLED",
            details="Rate limiting is not enabled",
            status_code=settings.RESPONSE_CODES["NOT_IMPLEMENTED"]
        )
    
    storage = get_rate_limit_storage()
    stats = storage.get_stats()
    
    return ResponseMiddleware.success_response(
        data=stats,
        message="Rate limit statistics retrieved successfully"
    )

# Include API routers
app.include_router(contest_router, tags=["Contests"])
app.include_router(problem_router, tags=["Problems"])
app.include_router(user_router, tags=["Users"])

# Add GraphQL endpoint if enabled
if settings.ENABLE_GRAPHQL:
    graphql_app = GraphQLRouter(schema)
    app.include_router(graphql_app, prefix="/graphql", tags=["GraphQL"])
    logger.info("GraphQL endpoint registered at /graphql")


# Set custom OpenAPI schema
app.openapi = lambda: custom_openapi_schema(app)


# Catch-all route for undefined endpoints
@app.api_route(
    "/{path:path}", 
    methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"], 
    tags=["Fallback"],
    summary="Undefined Endpoint Handler",
    description="Catch-all route that handles requests to undefined endpoints",
    response_description="Error response for undefined endpoints",
    responses={
        404: {
            "description": "Endpoint not found",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "Endpoint not found",
                        "error_code": "NOT_FOUND",
                        "details": "Endpoint 'GET /invalid-path' not found",
                        "timestamp": "2024-01-22T10:30:00Z"
                    }
                }
            }
        }
    }
)
async def catch_all(request: Request, path: str):
    """Catch-all route for undefined endpoints."""
    logger.warning(f"Undefined endpoint accessed: {request.method} /{path}")
    
    return ResponseMiddleware.error_response(
        error_key="NOT_FOUND",
        details=f"Endpoint '{request.method} /{path}' not found",
        status_code=settings.RESPONSE_CODES["NOT_FOUND"]
    )
