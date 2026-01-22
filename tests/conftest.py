"""
Pytest configuration and fixtures for the LeetCode FastAPI application.
"""

import pytest
import asyncio
from typing import AsyncGenerator, Generator
from unittest.mock import AsyncMock, MagicMock
import httpx
from fastapi.testclient import TestClient
from httpx import AsyncClient

from app.main import app
from app.clients.leetcode_client import LeetCodeGraphQLClient
from app.services.user_service import UserService
from app.services.problem_service import ProblemService
from app.services.contest_service import ContestService
from app.core.settings import Settings
from tests.fixtures.leetcode_responses import (
    LeetCodeMockResponses,
    get_user_profile_mock,
    get_daily_problem_mock,
    get_problem_list_mock,
    get_contest_list_mock,
    get_error_mock
)


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def test_settings() -> Settings:
    """Create test settings with safe defaults."""
    return Settings(
        DEBUG=True,
        ENABLE_CACHING=False,  # Disable caching for tests
        ENABLE_RATE_LIMITING=False,  # Disable rate limiting for tests
        CACHE_TTL=1,  # Short TTL for cache tests
        RATE_LIMIT_REQUESTS=1000,  # High limit for tests
        LEETCODE_GRAPHQL_URL="https://leetcode.com/graphql",
        LEETCODE_REFERER="https://leetcode.com"
    )


@pytest.fixture
def client() -> TestClient:
    """Create a test client for the FastAPI application."""
    return TestClient(app)


@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client for the FastAPI application."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def mock_leetcode_client() -> AsyncMock:
    """Create a mock LeetCode GraphQL client."""
    mock_client = AsyncMock(spec=LeetCodeGraphQLClient)
    
    # Configure default responses
    mock_client.execute_query.return_value = get_user_profile_mock()
    
    return mock_client


@pytest.fixture
def mock_user_service(mock_leetcode_client: AsyncMock) -> AsyncMock:
    """Create a mock user service."""
    mock_service = AsyncMock(spec=UserService)
    mock_service.client = mock_leetcode_client
    return mock_service


@pytest.fixture
def mock_problem_service(mock_leetcode_client: AsyncMock) -> AsyncMock:
    """Create a mock problem service."""
    mock_service = AsyncMock(spec=ProblemService)
    mock_service.client = mock_leetcode_client
    return mock_service


@pytest.fixture
def mock_contest_service(mock_leetcode_client: AsyncMock) -> AsyncMock:
    """Create a mock contest service."""
    mock_service = AsyncMock(spec=ContestService)
    mock_service.client = mock_leetcode_client
    return mock_service


@pytest.fixture
def mock_httpx_response() -> MagicMock:
    """Create a mock httpx response."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = get_user_profile_mock()
    mock_response.raise_for_status.return_value = None
    return mock_response


@pytest.fixture
def leetcode_mock_responses() -> LeetCodeMockResponses:
    """Provide access to LeetCode mock responses."""
    return LeetCodeMockResponses()


# HTTP mocking fixtures
@pytest.fixture
def mock_successful_leetcode_response():
    """Mock successful LeetCode API response."""
    def _mock_response(query_type: str = "user_profile", **kwargs):
        if query_type == "user_profile":
            return get_user_profile_mock(kwargs.get("username", "testuser"))
        elif query_type == "daily_problem":
            return get_daily_problem_mock()
        elif query_type == "problem_list":
            return get_problem_list_mock(
                kwargs.get("limit", 50), 
                kwargs.get("skip", 0)
            )
        elif query_type == "contest_list":
            return get_contest_list_mock()
        else:
            return get_user_profile_mock()
    
    return _mock_response


@pytest.fixture
def mock_error_leetcode_response():
    """Mock error LeetCode API response."""
    def _mock_error(message: str = "Test error"):
        return get_error_mock(message)
    
    return _mock_error


# Test data fixtures
@pytest.fixture
def sample_usernames() -> list[str]:
    """Provide sample usernames for testing."""
    return ["testuser", "john_doe", "alice_smith", "bob_jones", "invalid-user"]


@pytest.fixture
def sample_problem_slugs() -> list[str]:
    """Provide sample problem slugs for testing."""
    return ["two-sum", "add-two-numbers", "longest-substring", "median-arrays"]


@pytest.fixture
def sample_query_parameters() -> dict:
    """Provide sample query parameters for testing."""
    return {
        "limit": [10, 20, 50, 100],
        "skip": [0, 10, 50, 100],
        "difficulty": ["Easy", "Medium", "Hard"],
        "tags": ["array", "string", "dynamic-programming", "tree"],
        "year": [2020, 2021, 2022, 2023, 2024]
    }


# Security testing fixtures
@pytest.fixture
def malicious_inputs() -> dict:
    """Provide malicious inputs for security testing."""
    return {
        "sql_injection": ["'; DROP TABLE users; --", "1' OR '1'='1", "admin'--"],
        "xss_payloads": ["<script>alert('xss')</script>", "javascript:alert(1)", "<img src=x onerror=alert(1)>"],
        "path_traversal": ["../../../etc/passwd", "..\\..\\..\\windows\\system32\\config\\sam"],
        "command_injection": ["; ls -la", "| whoami", "&& cat /etc/passwd"],
        "oversized_input": ["x" * 10000, "a" * 100000],
        "null_bytes": ["test\x00.txt", "user\x00admin"],
        "unicode_attacks": ["\u202e", "\ufeff", "\u200b"]
    }


@pytest.fixture
def rate_limit_test_client() -> TestClient:
    """Create a test client with rate limiting enabled for testing."""
    # Temporarily enable rate limiting for specific tests
    from app.core.settings import settings
    original_rate_limiting = settings.ENABLE_RATE_LIMITING
    original_limit = settings.RATE_LIMIT_REQUESTS
    
    settings.ENABLE_RATE_LIMITING = True
    settings.RATE_LIMIT_REQUESTS = 5  # Low limit for testing
    
    client = TestClient(app)
    
    # Restore original settings after test
    def restore_settings():
        settings.ENABLE_RATE_LIMITING = original_rate_limiting
        settings.RATE_LIMIT_REQUESTS = original_limit
    
    client.restore_settings = restore_settings
    return client


# Performance testing fixtures
@pytest.fixture
def performance_test_data() -> dict:
    """Provide data for performance testing."""
    return {
        "concurrent_requests": [10, 50, 100, 200],
        "large_datasets": {
            "users": ["user_" + str(i) for i in range(1000)],
            "problems": ["problem_" + str(i) for i in range(5000)],
        },
        "complex_queries": [
            "query with multiple nested fields",
            "query with deep nesting (10+ levels)",
            "query requesting large result sets"
        ]
    }


# GraphQL testing fixtures
@pytest.fixture
def graphql_test_queries() -> dict:
    """Provide GraphQL queries for testing."""
    return {
        "user_query": """
            query GetUser($username: String!) {
                user(username: $username) {
                    username
                    githubUrl
                    ranking
                    reputation
                }
            }
        """,
        "daily_problem_query": """
            query GetDailyProblem {
                dailyProblem {
                    questionId
                    title
                    difficulty
                    likes
                    dislikes
                }
            }
        """,
        "malicious_query": """
            query MaliciousQuery {
                user(username: "test") {
                    username
                    profile {
                        badges {
                            name
                            icon
                            displayName
                        }
                    }
                }
            }
        """ * 1000,  # Extremely large query
        "invalid_query": "invalid graphql syntax {{"
    }


# Cleanup fixtures
@pytest.fixture(autouse=True)
def cleanup_after_test():
    """Cleanup after each test."""
    yield
    # Add any cleanup logic here if needed
    pass


# Markers for test categorization
def pytest_configure(config):
    """Configure pytest markers."""
    config.addinivalue_line("markers", "unit: Unit tests")
    config.addinivalue_line("markers", "integration: Integration tests")
    config.addinivalue_line("markers", "property: Property-based tests")
    config.addinivalue_line("markers", "security: Security tests")
    config.addinivalue_line("markers", "performance: Performance tests")
    config.addinivalue_line("markers", "slow: Slow running tests")