"""Response models for the LeetCode API."""

from pydantic import BaseModel, Field
from typing import Any, Optional
from datetime import datetime, timezone


class APIResponse(BaseModel):
    """
    Standard successful API response model.
    
    All successful API responses follow this consistent format to provide
    clear success indication, descriptive messages, and structured data.
    """
    success: bool = Field(
        True, 
        description="Indicates if the request was successful",
        example=True
    )
    message: str = Field(
        "Success", 
        description="Human-readable success message",
        example="User profile retrieved successfully"
    )
    data: Any = Field(
        description="Response data payload - structure varies by endpoint",
        example={"username": "example_user", "ranking": 12345}
    )
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="ISO 8601 timestamp when the response was generated",
        example="2024-01-22T10:30:00Z"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "User profile retrieved successfully",
                "data": {
                    "username": "example_user",
                    "profile": {
                        "ranking": 12345,
                        "reputation": 1500,
                        "real_name": "John Doe"
                    }
                },
                "timestamp": "2024-01-22T10:30:00Z"
            }
        }


class ErrorResponse(BaseModel):
    """
    Standard error response model.
    
    All error responses follow this consistent format to provide clear
    error indication, descriptive messages, and debugging information.
    """
    success: bool = Field(
        False, 
        description="Always false for error responses",
        example=False
    )
    message: str = Field(
        description="Human-readable error message",
        example="Missing or invalid username parameter"
    )
    error_code: str = Field(
        description="Machine-readable error code for programmatic handling",
        example="MISSING_USERNAME"
    )
    details: Optional[str] = Field(
        None,
        description="Additional error details for debugging (optional)",
        example="Username parameter cannot be empty or contain special characters"
    )
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="ISO 8601 timestamp when the error occurred",
        example="2024-01-22T10:30:00Z"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "message": "Missing or invalid username parameter",
                "error_code": "MISSING_USERNAME",
                "details": "Username parameter cannot be empty or contain special characters",
                "timestamp": "2024-01-22T10:30:00Z"
            }
        }