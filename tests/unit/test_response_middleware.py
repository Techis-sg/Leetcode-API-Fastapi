"""
Unit tests for the ResponseMiddleware.
"""

import pytest
from datetime import datetime
from fastapi import FastAPI
from fastapi.testclient import TestClient
from unittest.mock import patch

from app.middleware.response_middleware import ResponseMiddleware
from app.core.settings import settings


def test_success_response():
    """Test that success_response creates proper response format."""
    test_data = {"user": "test_user", "id": 123}
    
    response = ResponseMiddleware.success_response(
        data=test_data,
        message="User retrieved successfully"
    )
    
    assert response.status_code == 200
    
    # Parse the response content
    import json
    content = json.loads(response.body)
    
    assert content["success"] is True
    assert content["message"] == "User retrieved successfully"
    assert content["data"] == test_data
    assert "timestamp" in content


def test_error_response():
    """Test that error_response creates proper error format."""
    response = ResponseMiddleware.error_response(
        error_key="USER_NOT_FOUND",
        details="User 'nonexistent' does not exist"
    )
    
    assert response.status_code == 404
    
    # Parse the response content
    import json
    content = json.loads(response.body)
    
    assert content["success"] is False
    assert content["message"] == settings.ERROR_MESSAGES["USER_NOT_FOUND"]
    assert content["error_code"] == "USER_NOT_FOUND"
    assert content["details"] == "User 'nonexistent' does not exist"
    assert "timestamp" in content


def test_error_response_with_custom_message():
    """Test error_response with custom message override."""
    custom_message = "Custom error message"
    
    response = ResponseMiddleware.error_response(
        error_key="VALIDATION_ERROR",
        custom_message=custom_message
    )
    
    # Parse the response content
    import json
    content = json.loads(response.body)
    
    assert content["message"] == custom_message
    assert content["error_code"] == "VALIDATION_ERROR"


def test_validation_error_response():
    """Test validation_error_response formats validation errors correctly."""
    validation_errors = [
        {"loc": ["username"], "msg": "field required"},
        {"loc": ["age"], "msg": "ensure this value is greater than 0"}
    ]
    
    response = ResponseMiddleware.validation_error_response(validation_errors)
    
    assert response.status_code == 400
    
    # Parse the response content
    import json
    content = json.loads(response.body)
    
    assert content["success"] is False
    assert content["error_code"] == "VALIDATION_ERROR"
    assert "username: field required" in content["details"]
    assert "age: ensure this value is greater than 0" in content["details"]


def test_middleware_logging():
    """Test that middleware logs requests and responses."""
    app = FastAPI()
    app.add_middleware(ResponseMiddleware)
    
    @app.get("/test")
    async def test_endpoint():
        return ResponseMiddleware.success_response({"test": "data"})
    
    client = TestClient(app)
    
    with patch('app.middleware.response_middleware.logger') as mock_logger:
        response = client.get("/test")
        
        assert response.status_code == 200
        
        # Verify logging calls were made
        assert mock_logger.info.call_count >= 2  # Request and response logs
        
        # Check that request was logged
        request_log_calls = [call for call in mock_logger.info.call_args_list 
                           if "Incoming request" in str(call)]
        assert len(request_log_calls) > 0
        
        # Check that response was logged
        response_log_calls = [call for call in mock_logger.info.call_args_list 
                            if "Response:" in str(call)]
        assert len(response_log_calls) > 0


def test_middleware_exception_handling():
    """Test that middleware handles unhandled exceptions."""
    app = FastAPI()
    app.add_middleware(ResponseMiddleware)
    
    @app.get("/error")
    async def error_endpoint():
        raise ValueError("Test error")
    
    client = TestClient(app)
    
    with patch('app.middleware.response_middleware.logger') as mock_logger:
        response = client.get("/error")
        
        assert response.status_code == 500
        
        # Parse the response content
        content = response.json()
        assert content["success"] is False
        assert content["error_code"] == "INTERNAL_ERROR"
        
        # Verify error was logged
        assert mock_logger.error.called


def test_default_status_code_mapping():
    """Test that error keys map to correct default status codes."""
    from app.middleware.response_middleware import _get_default_status_code
    
    assert _get_default_status_code("USER_NOT_FOUND") == 404
    assert _get_default_status_code("VALIDATION_ERROR") == 400
    assert _get_default_status_code("RATE_LIMIT_EXCEEDED") == 429
    assert _get_default_status_code("LEETCODE_API_ERROR") == 503
    assert _get_default_status_code("UNKNOWN_ERROR") == 500  # Default fallback