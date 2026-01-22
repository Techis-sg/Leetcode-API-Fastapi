"""
Unit tests for comprehensive error handlers.
"""

import pytest
from unittest.mock import Mock
from fastapi import Request, HTTPException
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError

from app.core.error_handlers import (
    http_exception_handler,
    validation_exception_handler,
    pydantic_validation_exception_handler,
    leetcode_api_exception_handler,
    user_not_found_exception_handler,
    problem_not_found_exception_handler,
    general_exception_handler,
)
from app.models.exceptions import (
    LeetCodeAPIError,
    UserNotFoundError,
    ProblemNotFoundError,
)
from app.core.settings import settings


class TestErrorHandlers:
    """Test cases for error handlers."""

    def setup_method(self):
        """Set up test fixtures."""
        self.mock_request = Mock(spec=Request)
        self.mock_request.method = "GET"
        self.mock_request.url.path = "/test"
        self.mock_request.client.host = "127.0.0.1"

    @pytest.mark.asyncio
    async def test_http_exception_handler(self):
        """Test HTTP exception handler."""
        exc = HTTPException(status_code=404, detail="Not found")
        
        response = await http_exception_handler(self.mock_request, exc)
        
        assert response.status_code == 404
        response_data = response.body.decode()
        assert "NOT_FOUND" in response_data
        assert "Not found" in response_data

    @pytest.mark.asyncio
    async def test_validation_exception_handler(self):
        """Test request validation exception handler."""
        errors = [
            {
                "loc": ["query", "username"],
                "msg": "field required",
                "type": "value_error.missing"
            }
        ]
        exc = RequestValidationError(errors)
        
        response = await validation_exception_handler(self.mock_request, exc)
        
        assert response.status_code == settings.RESPONSE_CODES["BAD_REQUEST"]
        response_data = response.body.decode()
        assert "VALIDATION_ERROR" in response_data
        assert "query -> username" in response_data

    @pytest.mark.asyncio
    async def test_leetcode_api_exception_handler(self):
        """Test LeetCode API exception handler."""
        exc = LeetCodeAPIError("API is down", status_code=503)
        
        response = await leetcode_api_exception_handler(self.mock_request, exc)
        
        assert response.status_code == 503
        response_data = response.body.decode()
        assert "LEETCODE_API_UNAVAILABLE" in response_data
        assert "API is down" in response_data

    @pytest.mark.asyncio
    async def test_leetcode_api_timeout_exception_handler(self):
        """Test LeetCode API timeout exception handler."""
        exc = LeetCodeAPIError("Request timeout occurred")
        
        response = await leetcode_api_exception_handler(self.mock_request, exc)
        
        assert response.status_code == settings.RESPONSE_CODES["SERVICE_UNAVAILABLE"]
        response_data = response.body.decode()
        assert "NETWORK_TIMEOUT" in response_data
        assert "timeout" in response_data

    @pytest.mark.asyncio
    async def test_user_not_found_exception_handler(self):
        """Test user not found exception handler."""
        exc = UserNotFoundError("testuser")
        
        response = await user_not_found_exception_handler(self.mock_request, exc)
        
        assert response.status_code == settings.RESPONSE_CODES["NOT_FOUND"]
        response_data = response.body.decode()
        assert "USER_NOT_FOUND" in response_data
        assert "testuser" in response_data

    @pytest.mark.asyncio
    async def test_problem_not_found_exception_handler(self):
        """Test problem not found exception handler."""
        exc = ProblemNotFoundError("two-sum")
        
        response = await problem_not_found_exception_handler(self.mock_request, exc)
        
        assert response.status_code == settings.RESPONSE_CODES["NOT_FOUND"]
        response_data = response.body.decode()
        assert "PROBLEM_NOT_FOUND" in response_data
        assert "two-sum" in response_data

    @pytest.mark.asyncio
    async def test_general_exception_handler(self):
        """Test general exception handler."""
        exc = ValueError("Something went wrong")
        
        response = await general_exception_handler(self.mock_request, exc)
        
        assert response.status_code == settings.RESPONSE_CODES["SERVER_ERROR"]
        response_data = response.body.decode()
        assert "INTERNAL_ERROR" in response_data
        # In non-debug mode, internal error details should not be exposed
        if not settings.DEBUG:
            assert "Something went wrong" not in response_data
        else:
            assert "Something went wrong" in response_data

    @pytest.mark.asyncio
    async def test_pydantic_validation_exception_handler(self):
        """Test Pydantic validation exception handler."""
        # Create a mock ValidationError
        errors = [
            {
                "loc": ["field"],
                "msg": "invalid value",
                "type": "value_error"
            }
        ]
        
        # Mock ValidationError since it's complex to create directly
        exc = Mock(spec=ValidationError)
        exc.errors.return_value = errors
        
        response = await pydantic_validation_exception_handler(self.mock_request, exc)
        
        assert response.status_code == settings.RESPONSE_CODES["BAD_REQUEST"]
        response_data = response.body.decode()
        assert "VALIDATION_ERROR" in response_data