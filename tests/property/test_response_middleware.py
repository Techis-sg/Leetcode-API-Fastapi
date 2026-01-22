"""
Property-based tests for response middleware.

Tests Property 9: Response Middleware Usage
Validates: Requirements 6.7, 6.8
"""

import pytest
from hypothesis import given, strategies as st
from hypothesis.strategies import composite
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
import json

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from starlette.middleware.base import BaseHTTPMiddleware

from app.middleware.response_middleware import ResponseMiddleware
from app.models.responses import APIResponse, ErrorResponse
from app.core.settings import settings


# Strategy generators for creating test data
@composite
def api_response_data(draw):
    """Generate realistic API response data."""
    return draw(st.one_of(
        st.none(),
        st.text(),
        st.integers(),
        st.booleans(),
        st.lists(st.text()),
        st.dictionaries(
            keys=st.text(min_size=1, max_size=20),
            values=st.one_of(st.text(), st.integers(), st.booleans()),
            min_size=0,
            max_size=10
        )
    ))


@composite
def error_keys_and_messages(draw):
    """Generate error keys that exist in settings and some that don't."""
    valid_keys = list(settings.ERROR_MESSAGES.keys())
    invalid_keys = draw(st.text(min_size=1, max_size=30).filter(
        lambda x: x not in valid_keys and x.isalnum()
    ))
    
    return draw(st.one_of(
        st.sampled_from(valid_keys),  # Valid error keys
        st.just(invalid_keys)  # Invalid error keys
    ))


@composite
def http_status_codes(draw):
    """Generate various HTTP status codes."""
    return draw(st.one_of(
        st.sampled_from([200, 201, 202, 204]),  # Success codes
        st.sampled_from([400, 401, 403, 404, 422, 429]),  # Client error codes
        st.sampled_from([500, 501, 502, 503, 504]),  # Server error codes
        st.integers(min_value=100, max_value=599)  # Any valid HTTP code
    ))


@composite
def validation_errors(draw):
    """Generate realistic Pydantic validation errors."""
    num_errors = draw(st.integers(min_value=1, max_value=5))
    errors = []
    
    for _ in range(num_errors):
        error = {
            "loc": draw(st.lists(
                st.one_of(st.text(min_size=1, max_size=20), st.integers(min_value=0)),
                min_size=1,
                max_size=3
            )),
            "msg": draw(st.text(min_size=1, max_size=100)),
            "type": draw(st.sampled_from([
                "value_error", "type_error", "missing", "extra_forbidden"
            ]))
        }
        errors.append(error)
    
    return errors


class TestResponseMiddleware:
    """Property-based tests for response middleware functionality."""

    @given(api_response_data(), st.text(min_size=1, max_size=100), http_status_codes())
    def test_success_response_format_consistency(
        self, 
        data: Any, 
        message: str, 
        status_code: int
    ):
        """
        Feature: leetcode-fastapi-migration, Property 9: Response Middleware Usage
        
        For any API endpoint response, it should be processed through the centralized 
        response middleware with consistent formatting.
        """
        # Test success response creation
        response = ResponseMiddleware.success_response(
            data=data,
            message=message,
            status_code=status_code if 200 <= status_code < 300 else None
        )
        
        # Verify response is JSONResponse
        assert isinstance(response, JSONResponse)
        
        # Parse response content
        content = json.loads(response.body.decode())
        
        # Verify consistent structure
        assert "success" in content
        assert "message" in content
        assert "data" in content
        assert "timestamp" in content
        
        # Verify values
        assert content["success"] is True
        assert content["message"] == message
        assert content["data"] == data
        
        # Verify timestamp is valid ISO format
        timestamp_str = content["timestamp"]
        parsed_timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        assert isinstance(parsed_timestamp, datetime)
        
        # Verify status code
        expected_code = status_code if 200 <= status_code < 300 else settings.RESPONSE_CODES["SUCCESS"]
        assert response.status_code == expected_code

    @given(error_keys_and_messages(), st.one_of(st.none(), st.text()), http_status_codes())
    def test_error_response_format_consistency(
        self, 
        error_key: str, 
        details: Optional[str], 
        status_code: int
    ):
        """
        Feature: leetcode-fastapi-migration, Property 9: Response Middleware Usage
        
        For any error response, it should be processed through the centralized response 
        middleware with consistent error formatting.
        """
        # Test error response creation
        response = ResponseMiddleware.error_response(
            error_key=error_key,
            details=details,
            status_code=status_code if 400 <= status_code < 600 else None
        )
        
        # Verify response is JSONResponse
        assert isinstance(response, JSONResponse)
        
        # Parse response content
        content = json.loads(response.body.decode())
        
        # Verify consistent error structure
        assert "success" in content
        assert "message" in content
        assert "error_code" in content
        assert "details" in content
        assert "timestamp" in content
        
        # Verify values
        assert content["success"] is False
        assert content["error_code"] == error_key
        assert content["details"] == details
        
        # Verify message comes from settings or default
        expected_message = settings.ERROR_MESSAGES.get(error_key, "Unknown error occurred")
        assert content["message"] == expected_message
        
        # Verify timestamp is valid
        timestamp_str = content["timestamp"]
        parsed_timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        assert isinstance(parsed_timestamp, datetime)
        
        # Verify status code is appropriate for errors
        assert 400 <= response.status_code < 600

    @given(validation_errors(), st.one_of(st.none(), st.text()))
    def test_validation_error_response_format_consistency(
        self, 
        validation_errors: List[Dict[str, Any]], 
        details: Optional[str]
    ):
        """
        Feature: leetcode-fastapi-migration, Property 9: Response Middleware Usage
        
        For any validation error response, it should be processed through the centralized 
        response middleware with consistent validation error formatting.
        """
        # Test validation error response creation
        response = ResponseMiddleware.validation_error_response(
            validation_errors=validation_errors,
            details=details
        )
        
        # Verify response is JSONResponse
        assert isinstance(response, JSONResponse)
        
        # Parse response content
        content = json.loads(response.body.decode())
        
        # Verify consistent validation error structure
        assert "success" in content
        assert "message" in content
        assert "error_code" in content
        assert "details" in content
        assert "timestamp" in content
        
        # Verify values
        assert content["success"] is False
        assert content["error_code"] == "VALIDATION_ERROR"
        assert content["message"] == settings.ERROR_MESSAGES["VALIDATION_ERROR"]
        
        # Verify details contain formatted validation errors
        if content["details"]:
            details_str = content["details"]
            # Should contain field names and error messages
            for error in validation_errors:
                # At least one field from the error should be mentioned
                field_parts = [str(loc) for loc in error.get("loc", [])]
                if field_parts:
                    # Check if any field part is mentioned in details
                    assert any(part in details_str for part in field_parts if isinstance(part, str))
        
        # Verify status code is 400 (Bad Request)
        assert response.status_code == settings.RESPONSE_CODES["BAD_REQUEST"]

    @given(st.sampled_from(list(settings.ERROR_MESSAGES.keys())))
    def test_error_key_to_status_code_mapping_consistency(self, error_key: str):
        """
        Feature: leetcode-fastapi-migration, Property 9: Response Middleware Usage
        
        For any error key from settings, the response middleware should consistently 
        map it to an appropriate HTTP status code.
        """
        # Test error response with just error key (no custom status code)
        response = ResponseMiddleware.error_response(error_key=error_key)
        
        # Verify response has appropriate status code
        assert isinstance(response, JSONResponse)
        assert 400 <= response.status_code < 600
        
        # Parse content to verify error key is preserved
        content = json.loads(response.body.decode())
        assert content["error_code"] == error_key
        assert content["message"] == settings.ERROR_MESSAGES[error_key]
        
        # Verify status code mapping is consistent
        # Same error key should always produce same status code
        response2 = ResponseMiddleware.error_response(error_key=error_key)
        assert response2.status_code == response.status_code

    @given(api_response_data())
    def test_response_serialization_handles_all_data_types(self, data: Any):
        """
        Feature: leetcode-fastapi-migration, Property 9: Response Middleware Usage
        
        For any data type passed to the response middleware, it should serialize 
        properly without raising exceptions.
        """
        try:
            # Test success response with various data types
            response = ResponseMiddleware.success_response(data=data)
            
            # Should create valid JSONResponse
            assert isinstance(response, JSONResponse)
            
            # Should be able to parse the JSON content
            content = json.loads(response.body.decode())
            assert "data" in content
            
            # Data should be preserved (allowing for JSON serialization changes)
            # Note: Some Python types get converted during JSON serialization
            serialized_data = content["data"]
            
            # Verify basic type preservation for simple types
            if data is None:
                assert serialized_data is None
            elif isinstance(data, bool):
                assert isinstance(serialized_data, bool)
                assert serialized_data == data
            elif isinstance(data, (int, float)):
                assert isinstance(serialized_data, (int, float))
                assert serialized_data == data
            elif isinstance(data, str):
                assert isinstance(serialized_data, str)
                assert serialized_data == data
            elif isinstance(data, list):
                assert isinstance(serialized_data, list)
                assert len(serialized_data) == len(data)
            elif isinstance(data, dict):
                assert isinstance(serialized_data, dict)
                assert len(serialized_data) == len(data)
                
        except Exception as e:
            # Should not raise exceptions during serialization
            pytest.fail(f"Response serialization should handle all data types: {type(e).__name__}: {e}")

    @given(st.text(min_size=1, max_size=50))
    def test_custom_message_override_consistency(self, custom_message: str):
        """
        Feature: leetcode-fastapi-migration, Property 9: Response Middleware Usage
        
        For any custom error message provided, the response middleware should use it 
        instead of the default message from settings.
        """
        error_key = "VALIDATION_ERROR"  # Use a known error key
        
        # Test with custom message
        response = ResponseMiddleware.error_response(
            error_key=error_key,
            custom_message=custom_message
        )
        
        # Parse response content
        content = json.loads(response.body.decode())
        
        # Verify custom message is used instead of default
        assert content["message"] == custom_message
        assert content["message"] != settings.ERROR_MESSAGES[error_key]
        assert content["error_code"] == error_key

    @given(st.datetimes(min_value=datetime(2020, 1, 1), max_value=datetime(2030, 12, 31)))
    def test_timestamp_format_consistency(self, test_datetime: datetime):
        """
        Feature: leetcode-fastapi-migration, Property 9: Response Middleware Usage
        
        For any response created by the middleware, the timestamp should be in 
        consistent ISO format with timezone information.
        """
        # Create response (timestamp is auto-generated)
        response = ResponseMiddleware.success_response(data="test")
        
        # Parse response content
        content = json.loads(response.body.decode())
        
        # Verify timestamp format
        timestamp_str = content["timestamp"]
        
        # Should be able to parse as ISO format
        try:
            parsed_timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            assert isinstance(parsed_timestamp, datetime)
            
            # Should be recent (within last few seconds)
            now = datetime.now(timezone.utc)
            time_diff = abs((now - parsed_timestamp).total_seconds())
            assert time_diff < 10  # Should be very recent
            
        except ValueError as e:
            pytest.fail(f"Timestamp should be in valid ISO format: {e}")

    @given(st.lists(
        st.dictionaries(
            keys=st.sampled_from(["loc", "msg", "type"]),
            values=st.one_of(
                st.text(),
                st.lists(st.text()),
                st.integers()
            )
        ),
        min_size=0,
        max_size=10
    ))
    def test_validation_error_formatting_robustness(self, malformed_errors: List[Dict[str, Any]]):
        """
        Feature: leetcode-fastapi-migration, Property 9: Response Middleware Usage
        
        For any validation error list (even malformed), the response middleware should 
        handle it gracefully and produce a valid error response.
        """
        try:
            # Test with potentially malformed validation errors
            response = ResponseMiddleware.validation_error_response(
                validation_errors=malformed_errors
            )
            
            # Should always produce valid JSONResponse
            assert isinstance(response, JSONResponse)
            
            # Should be parseable JSON
            content = json.loads(response.body.decode())
            
            # Should have required error response structure
            assert content["success"] is False
            assert content["error_code"] == "VALIDATION_ERROR"
            assert isinstance(content["details"], (str, type(None)))
            
        except Exception as e:
            # Should not raise exceptions for malformed validation errors
            pytest.fail(f"Validation error formatting should be robust: {type(e).__name__}: {e}")

    @given(st.one_of(st.none(), st.text(), st.integers(), st.booleans()))
    def test_details_field_handling_consistency(self, details: Any):
        """
        Feature: leetcode-fastapi-migration, Property 9: Response Middleware Usage
        
        For any details value provided to error responses, the middleware should 
        handle it consistently and safely.
        """
        error_key = "INTERNAL_ERROR"
        
        # Convert details to string if not None or string
        if details is not None and not isinstance(details, str):
            details = str(details)
        
        response = ResponseMiddleware.error_response(
            error_key=error_key,
            details=details
        )
        
        # Parse response content
        content = json.loads(response.body.decode())
        
        # Verify details field handling
        if details is None:
            assert content["details"] is None
        else:
            assert content["details"] == details
            assert isinstance(content["details"], str)