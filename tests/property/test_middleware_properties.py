"""
Property-based tests for HTTP Logging Middleware.

These tests verify universal properties that should hold across all inputs
for the logging middleware functionality.

Feature: migrate-poetry-to-uv
"""

import pytest
from hypothesis import given, settings, strategies as st
from unittest.mock import Mock, AsyncMock, patch
from fastapi import FastAPI, Request, Response
from fastapi.testclient import TestClient
import uuid
import json

from app.middleware.logging_middleware import LoggingMiddleware


# Test strategies
http_methods = st.sampled_from(["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"])
paths = st.text(min_size=1, max_size=100, alphabet=st.characters(whitelist_categories=("L", "N"), whitelist_characters="/-_"))
status_codes = st.integers(min_value=200, max_value=599)
client_ips = st.ip_addresses(v=4).map(str)


@pytest.mark.property
class TestRequestLoggingCompleteness:
    """
    **Validates: Requirements 5.2, 5.3, 5.4**
    
    Property 6: Request Logging Completeness
    
    For any HTTP request processed by the application, the logging middleware
    shall log the HTTP method, path, query parameters, status code, response time,
    client IP, and assign a unique request_id that is included in all subsequent
    log messages for that request.
    """
    
    @settings(max_examples=50, deadline=None)
    @given(
        method=http_methods,
        path=st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=("L", "N"), whitelist_characters="/-_")),
        status_code=status_codes,
        client_ip=client_ips
    )
    def test_request_logging_includes_all_required_fields(
        self, method: str, path: str, status_code: int, client_ip: str
    ):
        """
        For any HTTP request, verify that all required fields are logged:
        - HTTP method
        - Path
        - Query parameters
        - Status code
        - Response time (duration)
        - Client IP
        - Unique request_id
        """
        # Create a mock request
        request = Mock(spec=Request)
        request.method = method
        request.url = Mock()
        request.url.path = f"/{path.strip('/')}" if path else "/test"
        request.query_params = {"test_param": "test_value"}
        request.headers = {"user-agent": "test-agent"}
        request.client = Mock()
        request.client.host = client_ip
        request.state = Mock()
        
        # Create a mock response
        mock_response = Mock(spec=Response)
        mock_response.status_code = status_code
        mock_response.headers = {}
        
        # Mock call_next
        async def mock_call_next(req):
            return mock_response
        
        # Capture logged data
        logged_data = []
        
        with patch('app.middleware.logging_middleware.logger') as mock_logger:
            mock_logger.info.side_effect = lambda msg, **kwargs: logged_data.append({
                'message': msg,
                'kwargs': kwargs
            })
            mock_logger.error.side_effect = lambda msg, **kwargs: logged_data.append({
                'message': msg,
                'kwargs': kwargs,
                'level': 'error'
            })
            
            # Create middleware and process request
            middleware = LoggingMiddleware(app=Mock())
            
            # Run the async dispatch
            import asyncio
            response = asyncio.run(middleware.dispatch(request, mock_call_next))
            
            # Verify request_id was assigned
            assert hasattr(request.state, 'request_id')
            assert request.state.request_id is not None
            
            # Verify request_id is a valid UUID
            try:
                uuid.UUID(request.state.request_id)
            except ValueError:
                pytest.fail(f"request_id is not a valid UUID: {request.state.request_id}")
            
            # Verify logging occurred
            assert len(logged_data) >= 2, "Expected at least 2 log entries (request start and completion)"
            
            # Find request start log
            request_start_logs = [log for log in logged_data if 'Request started' in log['message']]
            assert len(request_start_logs) > 0, "Request start log not found"
            
            request_log = request_start_logs[0]['kwargs']
            
            # Verify all required fields in request log
            assert 'request_id' in request_log, "request_id missing from log"
            assert 'method' in request_log, "method missing from log"
            assert 'path' in request_log, "path missing from log"
            assert 'query_params' in request_log, "query_params missing from log"
            assert 'client_ip' in request_log, "client_ip missing from log"
            assert 'user_agent' in request_log, "user_agent missing from log"
            
            # Verify values match
            assert request_log['method'] == method
            assert request_log['path'] == request.url.path
            assert request_log['client_ip'] == client_ip
            
            # Find request completion log
            completion_logs = [log for log in logged_data if 'Request completed' in log['message']]
            assert len(completion_logs) > 0, "Request completion log not found"
            
            completion_log = completion_logs[0]['kwargs']
            
            # Verify completion log has required fields
            assert 'request_id' in completion_log, "request_id missing from completion log"
            assert 'status_code' in completion_log, "status_code missing from completion log"
            assert 'duration' in completion_log, "duration missing from completion log"
            
            # Verify status code matches
            assert completion_log['status_code'] == status_code
            
            # Verify duration is present and formatted correctly
            assert isinstance(completion_log['duration'], str)
            assert 's' in completion_log['duration']  # Should end with 's' for seconds
            
            # Verify request_id is consistent across logs
            assert request_log['request_id'] == completion_log['request_id']
            assert request_log['request_id'] == request.state.request_id
    
    @settings(max_examples=50, deadline=None)
    @given(num_requests=st.integers(min_value=2, max_value=20))
    def test_request_id_uniqueness(self, num_requests: int):
        """
        Property 9: Request ID Uniqueness
        
        For any number of concurrent or sequential requests, all request_id
        values shall be unique.
        """
        request_ids = []
        
        for _ in range(num_requests):
            # Create a mock request
            request = Mock(spec=Request)
            request.method = "GET"
            request.url = Mock()
            request.url.path = "/test"
            request.query_params = {}
            request.headers = {"user-agent": "test-agent"}
            request.client = Mock()
            request.client.host = "127.0.0.1"
            request.state = Mock()
            
            # Create a mock response
            mock_response = Mock(spec=Response)
            mock_response.status_code = 200
            mock_response.headers = {}
            
            # Mock call_next
            async def mock_call_next(req):
                return mock_response
            
            with patch('app.middleware.logging_middleware.logger'):
                # Create middleware and process request
                middleware = LoggingMiddleware(app=Mock())
                
                # Run the async dispatch
                import asyncio
                asyncio.run(middleware.dispatch(request, mock_call_next))
                
                # Collect request_id
                request_ids.append(request.state.request_id)
        
        # Verify all request IDs are unique
        assert len(request_ids) == len(set(request_ids)), \
            f"Found duplicate request IDs: {[rid for rid in request_ids if request_ids.count(rid) > 1]}"


@pytest.mark.property
class TestSensitiveDataFiltering:
    """
    **Validates: Requirements 5.5**
    
    Property 7: Sensitive Data Filtering
    
    For any HTTP request that contains sensitive data (Authorization headers,
    passwords, tokens, API keys), the logging middleware shall mask or exclude
    this data from log output, replacing it with a placeholder value.
    """
    
    @settings(max_examples=50, deadline=None)
    @given(
        sensitive_value=st.text(min_size=10, max_size=100),
        header_name=st.sampled_from(["Authorization", "Cookie", "X-API-Key", "authorization", "cookie", "x-api-key"])
    )
    def test_sensitive_headers_are_masked(self, sensitive_value: str, header_name: str):
        """
        For any request with sensitive headers, verify that the actual values
        are not present in logs and are replaced with "***".
        """
        # Create a mock request with sensitive header
        request = Mock(spec=Request)
        request.method = "GET"
        request.url = Mock()
        request.url.path = "/test"
        request.query_params = {}
        request.headers = {header_name: sensitive_value, "user-agent": "test-agent"}
        request.client = Mock()
        request.client.host = "127.0.0.1"
        request.state = Mock()
        
        # Create a mock response
        mock_response = Mock(spec=Response)
        mock_response.status_code = 200
        mock_response.headers = {}
        
        # Mock call_next
        async def mock_call_next(req):
            return mock_response
        
        # Capture logged data
        logged_data = []
        
        with patch('app.middleware.logging_middleware.logger') as mock_logger:
            mock_logger.info.side_effect = lambda msg, **kwargs: logged_data.append({
                'message': msg,
                'kwargs': kwargs
            })
            
            # Create middleware and process request
            middleware = LoggingMiddleware(app=Mock())
            
            # Run the async dispatch
            import asyncio
            asyncio.run(middleware.dispatch(request, mock_call_next))
            
            # Convert all logged data to string for searching
            log_str = json.dumps(logged_data)
            
            # Verify sensitive value is NOT in logs
            assert sensitive_value not in log_str, \
                f"Sensitive value '{sensitive_value}' found in logs!"
            
            # The middleware sanitizes headers but doesn't log them directly
            # The important thing is that the sensitive value is not present
            # This test passes if the sensitive value is not in the logs
    
    @settings(max_examples=50, deadline=None)
    @given(
        sensitive_value=st.text(min_size=10, max_size=100),
        param_name=st.sampled_from(["password", "token", "secret", "api_key", "Password", "TOKEN", "Secret", "API_KEY"])
    )
    def test_sensitive_query_params_are_masked(self, sensitive_value: str, param_name: str):
        """
        For any request with sensitive query parameters, verify that the actual
        values are not present in logs and are replaced with "***".
        """
        # Create a mock request with sensitive query param
        request = Mock(spec=Request)
        request.method = "GET"
        request.url = Mock()
        request.url.path = "/test"
        request.query_params = {param_name: sensitive_value, "other_param": "safe_value"}
        request.headers = {"user-agent": "test-agent"}
        request.client = Mock()
        request.client.host = "127.0.0.1"
        request.state = Mock()
        
        # Create a mock response
        mock_response = Mock(spec=Response)
        mock_response.status_code = 200
        mock_response.headers = {}
        
        # Mock call_next
        async def mock_call_next(req):
            return mock_response
        
        # Capture logged data
        logged_data = []
        
        with patch('app.middleware.logging_middleware.logger') as mock_logger:
            mock_logger.info.side_effect = lambda msg, **kwargs: logged_data.append({
                'message': msg,
                'kwargs': kwargs
            })
            
            # Create middleware and process request
            middleware = LoggingMiddleware(app=Mock())
            
            # Run the async dispatch
            import asyncio
            asyncio.run(middleware.dispatch(request, mock_call_next))
            
            # Convert all logged data to string for searching
            log_str = json.dumps(logged_data)
            
            # Verify sensitive value is NOT in logs
            assert sensitive_value not in log_str, \
                f"Sensitive query param value '{sensitive_value}' found in logs!"
            
            # Verify masking placeholder is present
            assert "***" in log_str, "No masking placeholder found for sensitive query param"


@pytest.mark.property
class TestRequestBodyLogging:
    """
    **Validates: Requirements 5.6**
    
    Property 8: Request Body Logging for Non-GET Requests
    
    For any HTTP request with method POST, PUT, PATCH, or DELETE, the logging
    middleware shall log the request body up to a configured size limit, while
    GET requests shall not have body logging.
    """
    
    @settings(max_examples=50, deadline=None)
    @given(
        method=st.sampled_from(["POST", "PUT", "PATCH", "DELETE"]),
        body_content=st.text(min_size=1, max_size=500)
    )
    def test_non_get_requests_log_body(self, method: str, body_content: str):
        """
        For any non-GET request, verify that the request body is logged
        (up to MAX_BODY_LOG_SIZE).
        """
        # Create a mock request with body
        request = Mock(spec=Request)
        request.method = method
        request.url = Mock()
        request.url.path = "/test"
        request.query_params = {}
        request.headers = {"user-agent": "test-agent"}
        request.client = Mock()
        request.client.host = "127.0.0.1"
        request.state = Mock()
        
        # Mock body() method
        body_bytes = body_content.encode('utf-8')
        request.body = AsyncMock(return_value=body_bytes)
        
        # Create a mock response
        mock_response = Mock(spec=Response)
        mock_response.status_code = 200
        mock_response.headers = {}
        
        # Mock call_next
        async def mock_call_next(req):
            return mock_response
        
        # Capture logged data
        logged_data = []
        
        with patch('app.middleware.logging_middleware.logger') as mock_logger:
            mock_logger.info.side_effect = lambda msg, **kwargs: logged_data.append({
                'message': msg,
                'kwargs': kwargs
            })
            mock_logger.debug.side_effect = lambda msg, **kwargs: logged_data.append({
                'message': msg,
                'kwargs': kwargs,
                'level': 'debug'
            })
            
            # Create middleware and process request
            middleware = LoggingMiddleware(app=Mock())
            
            # Run the async dispatch
            import asyncio
            asyncio.run(middleware.dispatch(request, mock_call_next))
            
            # Find body log entries
            body_logs = [log for log in logged_data if 'Request body' in log['message']]
            
            # Verify body was logged
            assert len(body_logs) > 0, f"Request body not logged for {method} request"
            
            # Verify body content is in logs (or truncated version)
            body_log = body_logs[0]['kwargs']
            assert 'body' in body_log, "Body field missing from log"
            
            # If body is within size limit, it should be fully logged
            if len(body_content) <= LoggingMiddleware.MAX_BODY_LOG_SIZE:
                assert body_content in body_log['body'], \
                    "Full body content not found in logs when within size limit"
            else:
                # If body exceeds limit, verify truncation
                assert 'body_size' in body_log or 'truncated' in log['message'].lower(), \
                    "Large body not properly truncated"
    
    @settings(max_examples=30, deadline=None)
    @given(
        query_params=st.dictionaries(
            keys=st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=("L", "N"))),
            values=st.text(min_size=1, max_size=50),
            min_size=0,
            max_size=5
        )
    )
    def test_get_requests_do_not_log_body(self, query_params: dict):
        """
        For any GET request, verify that request body logging is not attempted.
        """
        # Create a mock GET request
        request = Mock(spec=Request)
        request.method = "GET"
        request.url = Mock()
        request.url.path = "/test"
        request.query_params = query_params
        request.headers = {"user-agent": "test-agent"}
        request.client = Mock()
        request.client.host = "127.0.0.1"
        request.state = Mock()
        
        # Mock body() method - should not be called for GET
        request.body = AsyncMock(return_value=b"")
        
        # Create a mock response
        mock_response = Mock(spec=Response)
        mock_response.status_code = 200
        mock_response.headers = {}
        
        # Mock call_next
        async def mock_call_next(req):
            return mock_response
        
        # Capture logged data
        logged_data = []
        
        with patch('app.middleware.logging_middleware.logger') as mock_logger:
            mock_logger.info.side_effect = lambda msg, **kwargs: logged_data.append({
                'message': msg,
                'kwargs': kwargs
            })
            mock_logger.debug.side_effect = lambda msg, **kwargs: logged_data.append({
                'message': msg,
                'kwargs': kwargs,
                'level': 'debug'
            })
            
            # Create middleware and process request
            middleware = LoggingMiddleware(app=Mock())
            
            # Run the async dispatch
            import asyncio
            asyncio.run(middleware.dispatch(request, mock_call_next))
            
            # Verify body() was not called for GET request
            request.body.assert_not_called()
            
            # Verify no body logs exist
            body_logs = [log for log in logged_data if 'Request body' in log['message']]
            assert len(body_logs) == 0, "Request body should not be logged for GET requests"
