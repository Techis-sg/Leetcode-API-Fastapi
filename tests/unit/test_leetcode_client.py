"""
Unit tests for the LeetCode GraphQL client.
"""

import pytest
import httpx
from unittest.mock import AsyncMock, patch
from pytest_httpx import HTTPXMock

from app.clients.leetcode_client import LeetCodeGraphQLClient
from app.models.exceptions import LeetCodeAPIError
from app.core.settings import settings


@pytest.fixture
def client():
    """Create a LeetCode GraphQL client instance for testing."""
    return LeetCodeGraphQLClient()


@pytest.fixture
def sample_query():
    """Sample GraphQL query for testing."""
    return """
    query GetUser($username: String!) {
        user(username: $username) {
            username
            profile {
                ranking
            }
        }
    }
    """


@pytest.fixture
def sample_variables():
    """Sample variables for GraphQL query."""
    return {"username": "testuser"}


@pytest.fixture
def successful_response():
    """Sample successful GraphQL response."""
    return {
        "data": {
            "user": {
                "username": "testuser",
                "profile": {
                    "ranking": 12345
                }
            }
        }
    }


@pytest.fixture
def error_response():
    """Sample GraphQL error response."""
    return {
        "errors": [
            {
                "message": "User not found",
                "locations": [{"line": 2, "column": 3}],
                "path": ["user"]
            }
        ]
    }


class TestLeetCodeGraphQLClient:
    """Test cases for LeetCode GraphQL client."""

    def test_client_initialization(self, client):
        """Test that client initializes with correct configuration."""
        assert client.base_url == settings.LEETCODE_GRAPHQL_URL
        assert client.headers["Content-Type"] == "application/json"
        assert client.headers["Referer"] == settings.LEETCODE_REFERER
        assert "User-Agent" in client.headers
        assert client.timeout == 30.0
        assert client.max_retries == 3
        assert client.retry_delay == 1.0

    @pytest.mark.asyncio
    async def test_successful_query_execution(
        self, client, sample_query, sample_variables, successful_response, httpx_mock: HTTPXMock
    ):
        """Test successful GraphQL query execution."""
        httpx_mock.add_response(
            method="POST",
            url=settings.LEETCODE_GRAPHQL_URL,
            json=successful_response,
            status_code=200
        )

        result = await client.execute_query(sample_query, sample_variables)

        assert result == successful_response["data"]

        # Verify the request was made correctly
        request = httpx_mock.get_request()
        assert request.method == "POST"
        assert request.url == settings.LEETCODE_GRAPHQL_URL
        assert request.headers["Content-Type"] == "application/json"
        assert request.headers["Referer"] == settings.LEETCODE_REFERER

        # Verify request payload
        request_data = request.read()
        import json
        payload = json.loads(request_data)
        assert payload["query"] == sample_query
        assert payload["variables"] == sample_variables

    @pytest.mark.asyncio
    async def test_query_execution_without_variables(
        self, client, sample_query, successful_response, httpx_mock: HTTPXMock
    ):
        """Test GraphQL query execution without variables."""
        httpx_mock.add_response(
            method="POST",
            url=settings.LEETCODE_GRAPHQL_URL,
            json=successful_response,
            status_code=200
        )

        result = await client.execute_query(sample_query)

        assert result == successful_response["data"]

        # Verify variables default to empty dict
        request = httpx_mock.get_request()
        request_data = request.read()
        import json
        payload = json.loads(request_data)
        assert payload["variables"] == {}

    @pytest.mark.asyncio
    async def test_graphql_error_handling(
        self, client, sample_query, sample_variables, error_response, httpx_mock: HTTPXMock
    ):
        """Test handling of GraphQL errors in response."""
        httpx_mock.add_response(
            method="POST",
            url=settings.LEETCODE_GRAPHQL_URL,
            json=error_response,
            status_code=200
        )

        with pytest.raises(LeetCodeAPIError) as exc_info:
            await client.execute_query(sample_query, sample_variables)

        assert "GraphQL errors: User not found" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_http_error_handling(
        self, client, sample_query, sample_variables, httpx_mock: HTTPXMock
    ):
        """Test handling of HTTP errors."""
        # Mock multiple responses for retry attempts
        for _ in range(4):  # max_retries + 1
            httpx_mock.add_response(
                method="POST",
                url=settings.LEETCODE_GRAPHQL_URL,
                status_code=500,
                text="Internal Server Error"
            )

        with pytest.raises(LeetCodeAPIError) as exc_info:
            await client.execute_query(sample_query, sample_variables)

        assert "HTTP error 500" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_invalid_json_response(
        self, client, sample_query, sample_variables, httpx_mock: HTTPXMock
    ):
        """Test handling of invalid JSON response."""
        httpx_mock.add_response(
            method="POST",
            url=settings.LEETCODE_GRAPHQL_URL,
            text="Invalid JSON",
            status_code=200
        )

        with pytest.raises(LeetCodeAPIError) as exc_info:
            await client.execute_query(sample_query, sample_variables)

        assert "Invalid JSON response" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_missing_data_in_response(
        self, client, sample_query, sample_variables, httpx_mock: HTTPXMock
    ):
        """Test handling of response without data field."""
        httpx_mock.add_response(
            method="POST",
            url=settings.LEETCODE_GRAPHQL_URL,
            json={"message": "Success"},
            status_code=200
        )

        with pytest.raises(LeetCodeAPIError) as exc_info:
            await client.execute_query(sample_query, sample_variables)

        assert "No data in GraphQL response" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_timeout_handling(self, client, sample_query, sample_variables):
        """Test handling of request timeouts."""
        with patch('httpx.AsyncClient.post') as mock_post:
            mock_post.side_effect = httpx.TimeoutException("Request timeout")

            with pytest.raises(LeetCodeAPIError) as exc_info:
                await client.execute_query(sample_query, sample_variables)

            assert "Request timeout after 30.0 seconds" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_network_error_handling(self, client, sample_query, sample_variables):
        """Test handling of network errors."""
        with patch('httpx.AsyncClient.post') as mock_post:
            mock_post.side_effect = httpx.RequestError("Connection failed")

            with pytest.raises(LeetCodeAPIError) as exc_info:
                await client.execute_query(sample_query, sample_variables)

            assert "Network error: Connection failed" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_retry_logic_on_timeout(self, client, sample_query, sample_variables):
        """Test retry logic on timeout errors."""
        with patch('httpx.AsyncClient.post') as mock_post, \
             patch('asyncio.sleep') as mock_sleep:
            
            mock_post.side_effect = httpx.TimeoutException("Request timeout")

            with pytest.raises(LeetCodeAPIError):
                await client.execute_query(sample_query, sample_variables)

            # Should retry max_retries times (3) plus initial attempt = 4 total calls
            assert mock_post.call_count == 4
            
            # Should sleep between retries (3 times)
            assert mock_sleep.call_count == 3

    @pytest.mark.asyncio
    async def test_retry_logic_on_server_error(
        self, client, sample_query, sample_variables, httpx_mock: HTTPXMock
    ):
        """Test retry logic on server errors (5xx)."""
        # Add multiple responses - first 3 are server errors, last one succeeds
        for _ in range(3):
            httpx_mock.add_response(
                method="POST",
                url=settings.LEETCODE_GRAPHQL_URL,
                status_code=503,
                text="Service Unavailable"
            )
        
        httpx_mock.add_response(
            method="POST",
            url=settings.LEETCODE_GRAPHQL_URL,
            json={"data": {"test": "success"}},
            status_code=200
        )

        with patch('asyncio.sleep'):
            result = await client.execute_query(sample_query, sample_variables)

        assert result == {"test": "success"}
        assert len(httpx_mock.get_requests()) == 4  # 3 retries + 1 success

    @pytest.mark.asyncio
    async def test_no_retry_on_client_error(
        self, client, sample_query, sample_variables, httpx_mock: HTTPXMock
    ):
        """Test that client errors (4xx) are not retried."""
        httpx_mock.add_response(
            method="POST",
            url=settings.LEETCODE_GRAPHQL_URL,
            status_code=400,
            text="Bad Request"
        )

        with pytest.raises(LeetCodeAPIError) as exc_info:
            await client.execute_query(sample_query, sample_variables)

        assert "HTTP error 400" in str(exc_info.value)
        assert len(httpx_mock.get_requests()) == 1  # No retries

    @pytest.mark.asyncio
    async def test_exponential_backoff(self, client, sample_query, sample_variables):
        """Test exponential backoff in retry logic."""
        with patch('httpx.AsyncClient.post') as mock_post, \
             patch('asyncio.sleep') as mock_sleep:
            
            mock_post.side_effect = httpx.TimeoutException("Request timeout")

            with pytest.raises(LeetCodeAPIError):
                await client.execute_query(sample_query, sample_variables)

            # Verify exponential backoff: 1s, 2s, 4s
            expected_delays = [1.0, 2.0, 4.0]
            actual_delays = [call[0][0] for call in mock_sleep.call_args_list]
            assert actual_delays == expected_delays

    @pytest.mark.asyncio
    async def test_health_check_success(self, client, httpx_mock: HTTPXMock):
        """Test successful health check."""
        httpx_mock.add_response(
            method="POST",
            url=settings.LEETCODE_GRAPHQL_URL,
            json={
                "data": {
                    "__schema": {
                        "queryType": {
                            "name": "Query"
                        }
                    }
                }
            },
            status_code=200
        )

        result = await client.health_check()
        assert result is True

    @pytest.mark.asyncio
    async def test_health_check_failure(self, client, httpx_mock: HTTPXMock):
        """Test health check failure."""
        # Mock multiple responses for retry attempts
        for _ in range(4):  # max_retries + 1
            httpx_mock.add_response(
                method="POST",
                url=settings.LEETCODE_GRAPHQL_URL,
                status_code=500,
                text="Server Error"
            )

        result = await client.health_check()
        assert result is False