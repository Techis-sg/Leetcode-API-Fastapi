"""
OpenAPI configuration and customization for the LeetCode FastAPI application.
"""

from typing import Dict, Any
from fastapi.openapi.utils import get_openapi
from fastapi import FastAPI


def custom_openapi_schema(app: FastAPI) -> Dict[str, Any]:
    """
    Generate custom OpenAPI schema with enhanced documentation.
    
    Args:
        app: FastAPI application instance
        
    Returns:
        Custom OpenAPI schema dictionary
    """
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
        servers=app.servers,
        tags=app.openapi_tags
    )

    # Add custom schema components
    openapi_schema["components"]["schemas"].update({
        "HTTPValidationError": {
            "title": "HTTPValidationError",
            "type": "object",
            "properties": {
                "detail": {
                    "title": "Detail",
                    "type": "array",
                    "items": {"$ref": "#/components/schemas/ValidationError"}
                }
            }
        },
        "ValidationError": {
            "title": "ValidationError", 
            "required": ["loc", "msg", "type"],
            "type": "object",
            "properties": {
                "loc": {
                    "title": "Location",
                    "type": "array",
                    "items": {"anyOf": [{"type": "string"}, {"type": "integer"}]}
                },
                "msg": {"title": "Message", "type": "string"},
                "type": {"title": "Error Type", "type": "string"}
            }
        }
    })

    # Add security schemes (even though we don't use auth, for completeness)
    openapi_schema["components"]["securitySchemes"] = {
        "ApiKeyAuth": {
            "type": "apiKey",
            "in": "header",
            "name": "X-API-Key",
            "description": "API Key authentication (not currently required)"
        }
    }

    # Add common response schemas
    openapi_schema["components"]["responses"] = {
        "ValidationError": {
            "description": "Validation Error",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/HTTPValidationError"},
                    "example": {
                        "detail": [
                            {
                                "loc": ["query", "limit"],
                                "msg": "ensure this value is greater than or equal to 1",
                                "type": "value_error.number.not_ge"
                            }
                        ]
                    }
                }
            }
        },
        "NotFound": {
            "description": "Resource Not Found",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "example": {
                        "success": False,
                        "message": "User not found",
                        "error_code": "USER_NOT_FOUND",
                        "details": "User 'nonexistent' does not exist on LeetCode",
                        "timestamp": "2024-01-22T10:30:00Z"
                    }
                }
            }
        },
        "RateLimited": {
            "description": "Rate Limit Exceeded",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "example": {
                        "success": False,
                        "message": "Too many requests from this IP, try again in 1 hour",
                        "error_code": "RATE_LIMIT_EXCEEDED",
                        "details": "Rate limit: 120 requests per hour",
                        "timestamp": "2024-01-22T10:30:00Z"
                    }
                }
            }
        },
        "ServiceUnavailable": {
            "description": "Service Unavailable",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "example": {
                        "success": False,
                        "message": "Error communicating with LeetCode API",
                        "error_code": "LEETCODE_API_ERROR",
                        "details": "LeetCode API returned HTTP 503",
                        "timestamp": "2024-01-22T10:30:00Z"
                    }
                }
            }
        },
        "InternalError": {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ErrorResponse"},
                    "example": {
                        "success": False,
                        "message": "Internal server error",
                        "error_code": "INTERNAL_ERROR",
                        "details": None,
                        "timestamp": "2024-01-22T10:30:00Z"
                    }
                }
            }
        }
    }

    # Add external documentation links
    openapi_schema["externalDocs"] = {
        "description": "LeetCode Official Website",
        "url": "https://leetcode.com"
    }

    # Add custom info
    openapi_schema["info"]["x-logo"] = {
        "url": "https://leetcode.com/static/images/LeetCode_logo_rvs.png",
        "altText": "LeetCode Logo"
    }

    app.openapi_schema = openapi_schema
    return app.openapi_schema


# Common response examples for reuse
COMMON_RESPONSES = {
    400: {
        "description": "Bad Request - Invalid parameters",
        "content": {
            "application/json": {
                "example": {
                    "success": False,
                    "message": "Invalid input parameters",
                    "error_code": "VALIDATION_ERROR",
                    "details": "Parameter 'limit' must be between 1 and 100",
                    "timestamp": "2024-01-22T10:30:00Z"
                }
            }
        }
    },
    404: {
        "description": "Not Found - Resource does not exist",
        "content": {
            "application/json": {
                "example": {
                    "success": False,
                    "message": "User not found",
                    "error_code": "USER_NOT_FOUND", 
                    "details": "User 'nonexistent' does not exist on LeetCode",
                    "timestamp": "2024-01-22T10:30:00Z"
                }
            }
        }
    },
    429: {
        "description": "Rate Limited - Too many requests",
        "content": {
            "application/json": {
                "example": {
                    "success": False,
                    "message": "Too many requests from this IP, try again in 1 hour",
                    "error_code": "RATE_LIMIT_EXCEEDED",
                    "details": "Rate limit: 120 requests per hour",
                    "timestamp": "2024-01-22T10:30:00Z"
                }
            }
        }
    },
    503: {
        "description": "Service Unavailable - LeetCode API error",
        "content": {
            "application/json": {
                "example": {
                    "success": False,
                    "message": "Error communicating with LeetCode API",
                    "error_code": "LEETCODE_API_ERROR",
                    "details": "LeetCode API returned HTTP 503",
                    "timestamp": "2024-01-22T10:30:00Z"
                }
            }
        }
    },
    500: {
        "description": "Internal Server Error",
        "content": {
            "application/json": {
                "example": {
                    "success": False,
                    "message": "Internal server error", 
                    "error_code": "INTERNAL_ERROR",
                    "details": None,
                    "timestamp": "2024-01-22T10:30:00Z"
                }
            }
        }
    }
}


# Parameter examples for reuse
PARAMETER_EXAMPLES = {
    "username": {
        "description": "LeetCode username",
        "example": "johndoe123"
    },
    "titleSlug": {
        "description": "Problem title slug (URL-friendly identifier)",
        "example": "two-sum"
    },
    "limit": {
        "description": "Maximum number of items to return",
        "example": 50
    },
    "skip": {
        "description": "Number of items to skip for pagination",
        "example": 0
    },
    "difficulty": {
        "description": "Problem difficulty level",
        "example": "Medium"
    },
    "tags": {
        "description": "Comma-separated list of topic tags",
        "example": "array,hash-table"
    },
    "year": {
        "description": "Year for filtering (YYYY format)",
        "example": 2024
    }
}