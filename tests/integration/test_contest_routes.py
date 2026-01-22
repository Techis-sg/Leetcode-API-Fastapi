"""
Integration tests for contest REST endpoints.

These tests verify that the contest routes are properly registered and
handle requests correctly, including error cases.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from app.main import app
from app.models.contest import Contest, ContestHistory
from app.models.exceptions import LeetCodeAPIError
from datetime import datetime


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def mock_contest_data():
    """Mock contest data for testing."""
    return Contest(
        contest_id=123,
        title="Weekly Contest 123",
        title_slug="weekly-contest-123",
        start_time=datetime(2024, 1, 22, 10, 30),
        duration=5400,  # 90 minutes in seconds
        is_virtual=False,
        is_private=False,
        description="Test contest description",
        card_img="https://example.com/contest.jpg",
        origin_start_time=datetime(2024, 1, 22, 10, 30)
    )


class TestContestRoutes:
    """Test cases for contest REST endpoints."""

    def test_all_contests_endpoint_exists(self, client):
        """Test that all contests endpoint is registered and working."""
        response = client.get("/contests")
        # Should return 200 for success or 503 for API error, not 404 (endpoint not found)
        assert response.status_code != 404
        assert response.status_code in [200, 503]  # Valid responses

    def test_upcoming_contests_endpoint_exists(self, client):
        """Test that upcoming contests endpoint is registered and working."""
        response = client.get("/contests/upcoming")
        assert response.status_code != 404
        assert response.status_code in [200, 503]  # Valid responses

    def test_upcoming_contests_with_limit(self, client):
        """Test that upcoming contests endpoint accepts limit parameter."""
        response = client.get("/contests/upcoming?limit=10")
        assert response.status_code != 404
        assert response.status_code in [200, 400, 503]  # Valid responses

    def test_upcoming_contests_invalid_limit(self, client):
        """Test that upcoming contests endpoint validates limit parameter."""
        # Test limit too high
        response = client.get("/contests/upcoming?limit=200")
        assert response.status_code == 400  # Validation error
        
        # Test limit too low
        response = client.get("/contests/upcoming?limit=0")
        assert response.status_code == 400  # Validation error

    def test_past_contests_endpoint_exists(self, client):
        """Test that past contests endpoint is registered and working."""
        response = client.get("/contests/past")
        assert response.status_code != 404
        assert response.status_code in [200, 503]  # Valid responses

    def test_past_contests_with_parameters(self, client):
        """Test that past contests endpoint accepts limit and days_back parameters."""
        response = client.get("/contests/past?limit=5&days_back=7")
        assert response.status_code != 404
        assert response.status_code in [200, 400, 503]  # Valid responses

    def test_past_contests_invalid_parameters(self, client):
        """Test that past contests endpoint validates parameters."""
        # Test invalid days_back
        response = client.get("/contests/past?days_back=0")
        assert response.status_code == 400  # Validation error
        
        # Test days_back too high
        response = client.get("/contests/past?days_back=400")
        assert response.status_code == 400  # Validation error

    def test_contest_by_slug_endpoint_exists(self, client):
        """Test that contest by slug endpoint is registered and working."""
        response = client.get("/contests/weekly-contest-123")
        assert response.status_code != 404
        assert response.status_code in [200, 404, 503]  # Valid responses (404 for not found contest)

    def test_contest_search_endpoint_exists(self, client):
        """Test that contest search endpoint is registered and working."""
        response = client.get("/contests/search?q=weekly")
        assert response.status_code != 404
        assert response.status_code in [200, 400, 503]  # Valid responses

    def test_contest_search_empty_query(self, client):
        """Test that contest search endpoint validates query parameter."""
        # Missing query parameter
        response = client.get("/contests/search")
        assert response.status_code == 400  # Our middleware converts validation errors to 400

    def test_contests_by_year_endpoint_exists(self, client):
        """Test that contests by year endpoint is registered and working."""
        response = client.get("/contests/year/2024")
        assert response.status_code != 404
        assert response.status_code in [200, 400, 503]  # Valid responses

    def test_contests_by_year_invalid_year(self, client):
        """Test that contests by year endpoint validates year parameter."""
        # Test year too low
        response = client.get("/contests/year/2009")
        assert response.status_code == 400  # Our middleware converts validation errors to 400
        
        # Test year too high
        response = client.get("/contests/year/2101")
        assert response.status_code == 400  # Our middleware converts validation errors to 400

    def test_contest_statistics_endpoint_exists(self, client):
        """Test that contest statistics endpoint is registered and working."""
        response = client.get("/contests/statistics")
        assert response.status_code != 404
        assert response.status_code in [200, 503]  # Valid responses

    def test_all_contest_endpoints_registered(self, client):
        """Test that all expected contest endpoints are registered."""
        endpoints = [
            "/contests",
            "/contests/upcoming",
            "/contests/past",
            "/contests/statistics",
            "/contests/search?q=test",
            "/contests/weekly-contest-123",
            "/contests/year/2024"
        ]
        
        for endpoint in endpoints:
            response = client.get(endpoint)
            # Should not be 404 (not found) - endpoints should exist
            assert response.status_code != 404, f"Endpoint {endpoint} not found"
            # Should be valid response codes
            assert response.status_code in [200, 400, 404, 422, 503], f"Unexpected status {response.status_code} for {endpoint}"

    def test_legacy_endpoints_registered(self, client):
        """Test that legacy endpoints are registered for backward compatibility."""
        legacy_endpoints = [
            "/allContests",
            "/upcomingContests"
        ]
        
        for endpoint in legacy_endpoints:
            response = client.get(endpoint)
            # Should not be 404 (not found) - endpoints should exist
            assert response.status_code != 404, f"Legacy endpoint {endpoint} not found"
            # Should be valid response codes
            assert response.status_code in [200, 503], f"Unexpected status {response.status_code} for {endpoint}"

    def test_all_contests_success_response(self, client, mock_contest_data):
        """Test successful all contests response with mocked service."""
        from app.core.dependencies import get_contest_service
        
        mock_service = AsyncMock()
        mock_service.get_all_contests.return_value = [mock_contest_data]
        
        # Override the dependency
        app.dependency_overrides[get_contest_service] = lambda: mock_service
        
        try:
            response = client.get("/contests")
            assert response.status_code == 200
            
            data = response.json()
            assert data["success"] is True
            assert "data" in data
            assert "contests" in data["data"]
            assert len(data["data"]["contests"]) == 1
            assert data["data"]["contests"][0]["title"] == "Weekly Contest 123"
        finally:
            # Clean up the override
            app.dependency_overrides.clear()

    def test_upcoming_contests_success_response(self, client):
        """Test successful upcoming contests response with mocked service."""
        from app.core.dependencies import get_contest_service
        
        mock_contest_dict = {
            "contest_id": 124,
            "title": "Weekly Contest 124",
            "title_slug": "weekly-contest-124",
            "start_time": "2024-01-29T10:30:00",
            "duration": 5400,
            "is_virtual": False,
            "is_private": False
        }
        mock_service = AsyncMock()
        mock_service.get_upcoming_contests.return_value = [mock_contest_dict]
        
        # Override the dependency
        app.dependency_overrides[get_contest_service] = lambda: mock_service
        
        try:
            response = client.get("/contests/upcoming")
            assert response.status_code == 200
            
            data = response.json()
            assert data["success"] is True
            assert "data" in data
            assert "contests" in data["data"]
            assert len(data["data"]["contests"]) == 1
        finally:
            # Clean up the override
            app.dependency_overrides.clear()

    def test_contests_leetcode_api_error(self, client):
        """Test contest response when LeetCode API fails."""
        from app.core.dependencies import get_contest_service
        
        mock_service = AsyncMock()
        mock_service.get_all_contests.side_effect = LeetCodeAPIError("LeetCode API is down")
        
        # Override the dependency
        app.dependency_overrides[get_contest_service] = lambda: mock_service
        
        try:
            response = client.get("/contests")
            assert response.status_code == 503
            
            data = response.json()
            assert data["success"] is False
            assert data["error_code"] == "LEETCODE_API_ERROR"
        finally:
            # Clean up the override
            app.dependency_overrides.clear()

    def test_contest_by_slug_not_found(self, client):
        """Test contest by slug response when contest is not found."""
        from app.core.dependencies import get_contest_service
        
        mock_service = AsyncMock()
        mock_service.get_contest_by_slug.return_value = None
        
        # Override the dependency
        app.dependency_overrides[get_contest_service] = lambda: mock_service
        
        try:
            response = client.get("/contests/nonexistent-contest")
            assert response.status_code == 404
            
            data = response.json()
            assert data["success"] is False
            assert data["error_code"] == "NOT_FOUND"
        finally:
            # Clean up the override
            app.dependency_overrides.clear()

    def test_openapi_documentation_includes_contest_routes(self, client):
        """Test that contest routes are included in OpenAPI documentation."""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        
        openapi_spec = response.json()
        paths = openapi_spec["paths"]
        
        # Check that some key contest endpoints are documented
        assert "/contests" in paths
        assert "/contests/upcoming" in paths
        assert "/contests/past" in paths
        assert "/contests/statistics" in paths
        assert "/contests/search" in paths
        assert "/contests/{title_slug}" in paths
        assert "/contests/year/{year}" in paths