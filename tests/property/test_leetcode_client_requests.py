"""
Property-based tests for LeetCode GraphQL client request format.

Tests Property 5: LeetCode Client Request Format
**Validates: Requirements 3.1, 3.2**
"""

import pytest
from hypothesis import given, strategies as st, settings
from hypothesis.strategies import composite
import json
from typing import Dict, Any, Optional
import httpx
from unittest.mock import AsyncMock, patch, Mock
import asyncio

from app.clients.leetcode_client import LeetCodeGraphQLClient
from app.core.settings import settings as app_settings


@composite
def graphql_query_strings(draw):
    """Generate valid GraphQL query strings."""
    query_types = [
        "query GetUser($username: String!) { user(username: $username) { username } }",
        "query GetDailyProblem { activeDailyCodingChallengeQuestion { question { title } } }",
        "{ __schema { queryType { name } } }",  # Introspection query
    ]
    return draw(st.sampled_from(query_types))


@composite
def graphql_variables(draw):
    """Generate valid GraphQL variables."""
    variable_options = [
        None,
        {},
        {"username": draw(st.text(min_size=1, max_size=20))},
        {"limit": draw(st.integers(min_value=1, max_value=50))},
    ]
    return draw(st.sampled_from(variable_options))


@composite
def successful_graphql_response(draw):
    """Generate valid GraphQL response data."""
    return {
        "data": draw(st.dictionaries(
            keys=st.text(min_size=1, max_size=10),
            values=st.one_of(
                st.text(max_size=20),
                st.integers(),
                st.booleans(),
                st.none()
            ),
            min_size=1,
            max_size=3
        ))
    }


class TestLeetCodeClientRequestFormat:
    """Property-based tests for LeetCode GraphQL client request format."""

    @given(graphql_query_strings(), graphql_variables(), successful_graphql_response())
    @settings(max_examples=10)
    def test_graphql_request_uses_correct_http_method_and_headers(
        self, 
        query, 
        variables, 
        response_data
    ):
        """
        **Feature: leetcode-fastapi-migration, Property 5: LeetCode Client Request Format**
        
        For any GraphQL query sent to LeetCode's backend, the request should use POST method 
        with correct headers and query format.
        **Validates: Requirements 3.1, 3.2**
        """
        async def run_test():
            # Mock the httpx.AsyncClient.post method
            with patch('httpx.AsyncClient.post') as mock_post:
                # Setup mock response - use Mock instead of AsyncMock for response object
                # since httpx response methods like json() are synchronous
                from unittest.mock import Mock
                mock_response = Mock()
                mock_response.status_code = 200
                mock_response.json.return_value = response_data
                mock_response.raise_for_status.return_value = None
                mock_post.return_value = mock_response
                
                # Create client and execute query
                client = LeetCodeGraphQLClient()
                await client.execute_query(query, variables)
                
                # Verify the request was made correctly
                mock_post.assert_called_once()
                call_args = mock_post.call_args
                
                # Property: Must use correct URL (first positional argument)
                assert call_args[0][0] == app_settings.LEETCODE_GRAPHQL_URL, \
                    f"Expected URL {app_settings.LEETCODE_GRAPHQL_URL}, got {call_args[0][0]}"
                
                # Property: Must include required headers (keyword argument)
                headers = call_args[1]['headers']
                assert headers["Content-Type"] == "application/json", \
                    f"Expected Content-Type 'application/json', got {headers.get('Content-Type')}"
                
                assert headers["Referer"] == app_settings.LEETCODE_REFERER, \
                    f"Expected Referer '{app_settings.LEETCODE_REFERER}', got {headers.get('Referer')}"
                
                assert "User-Agent" in headers, "User-Agent header must be present"
                
                # Property: Request body must be valid JSON with correct structure (keyword argument)
                payload = call_args[1]['json']
                
                # Property: Payload must contain 'query' field
                assert "query" in payload, "Request payload must contain 'query' field"
                assert payload["query"] == query, f"Query field must match input query"
                
                # Property: Payload must contain 'variables' field
                assert "variables" in payload, "Request payload must contain 'variables' field"
                expected_variables = variables if variables is not None else {}
                assert payload["variables"] == expected_variables, \
                    f"Variables field must match input variables (or empty dict if None)"
        
        # Run the async test
        asyncio.run(run_test())

    @given(graphql_query_strings())
    @settings(max_examples=10)
    def test_graphql_request_format_consistency_without_variables(
        self, 
        query
    ):
        """
        **Feature: leetcode-fastapi-migration, Property 5: LeetCode Client Request Format**
        
        For any GraphQL query sent without variables, the request should still include 
        an empty variables object in the payload.
        **Validates: Requirements 3.1, 3.2**
        """
        async def run_test():
            # Mock the httpx.AsyncClient.post method
            with patch('httpx.AsyncClient.post') as mock_post:
                # Setup mock response - use Mock instead of AsyncMock for response object
                from unittest.mock import Mock
                mock_response = Mock()
                mock_response.status_code = 200
                mock_response.json.return_value = {"data": {"test": "success"}}
                mock_response.raise_for_status.return_value = None
                mock_post.return_value = mock_response
                
                # Create client and execute query without variables
                client = LeetCodeGraphQLClient()
                await client.execute_query(query)
                
                # Verify the request format
                call_args = mock_post.call_args
                payload = call_args[1]['json']
                
                # Property: Variables should default to empty dict when not provided
                assert payload["variables"] == {}, \
                    "Variables field should be empty dict when not provided"
                
                # Property: Query should be preserved exactly
                assert payload["query"] == query, \
                    "Query field should match the input query exactly"
        
        # Run the async test
        asyncio.run(run_test())

    @given(st.text(min_size=1, max_size=100))
    @settings(max_examples=10)
    def test_graphql_request_handles_arbitrary_query_strings(
        self, 
        arbitrary_query
    ):
        """
        **Feature: leetcode-fastapi-migration, Property 5: LeetCode Client Request Format**
        
        For any string passed as a GraphQL query, the client should format the request 
        correctly regardless of query content validity.
        **Validates: Requirements 3.1, 3.2**
        """
        async def run_test():
            # Mock the httpx.AsyncClient.post method
            with patch('httpx.AsyncClient.post') as mock_post:
                # Setup mock response - use Mock instead of AsyncMock for response object
                from unittest.mock import Mock
                mock_response = Mock()
                mock_response.status_code = 200
                mock_response.json.return_value = {"data": {"result": "test"}}
                mock_response.raise_for_status.return_value = None
                mock_post.return_value = mock_response
                
                # Create client and execute query
                client = LeetCodeGraphQLClient()
                await client.execute_query(arbitrary_query)
                
                # Verify request format is consistent regardless of query content
                call_args = mock_post.call_args
                
                # Property: HTTP method and headers should be consistent
                assert call_args[0][0] == app_settings.LEETCODE_GRAPHQL_URL
                headers = call_args[1]['headers']
                assert headers["Content-Type"] == "application/json"
                assert headers["Referer"] == app_settings.LEETCODE_REFERER
                
                # Property: Request body should be valid JSON with correct structure
                payload = call_args[1]['json']
                
                assert "query" in payload
                assert "variables" in payload
                assert payload["query"] == arbitrary_query
                assert isinstance(payload["variables"], dict)
        
        # Run the async test
        asyncio.run(run_test())

    @given(
        graphql_query_strings(),
        st.dictionaries(
            keys=st.text(min_size=1, max_size=10),
            values=st.one_of(
                st.text(max_size=20),
                st.integers(),
                st.booleans(),
                st.none()
            ),
            min_size=0,
            max_size=3
        )
    )
    @settings(max_examples=10)
    def test_graphql_request_preserves_complex_variables(
        self, 
        query, 
        complex_variables
    ):
        """
        **Feature: leetcode-fastapi-migration, Property 5: LeetCode Client Request Format**
        
        For any GraphQL query with complex variable structures, the client should 
        preserve the exact variable structure in the request payload.
        **Validates: Requirements 3.1, 3.2**
        """
        async def run_test():
            # Mock the httpx.AsyncClient.post method
            with patch('httpx.AsyncClient.post') as mock_post:
                # Setup mock response - use Mock instead of AsyncMock for response object
                from unittest.mock import Mock
                mock_response = Mock()
                mock_response.status_code = 200
                mock_response.json.return_value = {"data": {"variables_test": "success"}}
                mock_response.raise_for_status.return_value = None
                mock_post.return_value = mock_response
                
                # Create client and execute query
                client = LeetCodeGraphQLClient()
                await client.execute_query(query, complex_variables)
                
                # Verify variable preservation
                call_args = mock_post.call_args
                payload = call_args[1]['json']
                
                # Property: Variables should be preserved exactly as provided
                assert payload["variables"] == complex_variables, \
                    "Complex variables should be preserved exactly in the request payload"
                
                # Property: Variables should be JSON-serializable
                try:
                    json.dumps(payload["variables"])
                except (TypeError, ValueError) as e:
                    pytest.fail(f"Variables should be JSON-serializable: {e}")
        
        # Run the async test
        asyncio.run(run_test())