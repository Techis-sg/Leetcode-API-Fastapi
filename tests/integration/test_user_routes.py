"""
Integration tests for user REST endpoints.

These tests verify that the user routes are properly registered and
handle requests correctly, including error cases.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from app.main import app
from app.models.user import UserData, UserProfile, Badge
from app.models.exceptions import LeetCodeAPIError


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def mock_user_data():
    """Mock user data for testing."""
    return UserData(
        username="testuser",
        github_url="https://github.com/testuser",
        twitter_url=None,
        linkedin_url=None,
        profile=UserProfile(
            real_name="Test User",
            user_avatar="https://example.com/avatar.jpg",
            birthday=None,
            ranking=12345,
            reputation=100,
            websites=[],
            country_name="US",
            company="Test Company",
            school=None,
            skill_tags=["Python", "JavaScript"],
            about_me="Test user description"
        ),
        badges=[
            Badge(
                name="test_badge",
                icon="https://example.com/badge.png",
                display_name="Test Badge"
            )
        ],
        active_badge=None,
        upcoming_badges=[],
        submit_stats={},
        submission_calendar=None
    )


class TestUserRoutes:
    """Test cases for user REST endpoints."""

    def test_user_profile_endpoint_exists(self, client):
        """Test that user profile endpoint is registered and working."""
        response = client.get("/testuser")
        # Should return 200 for valid user or 400 for invalid user, not 404 (endpoint not found)
        assert response.status_code != 404
        assert response.status_code in [200, 400, 503]  # Valid responses

    def test_user_badges_endpoint_exists(self, client):
        """Test that user badges endpoint is registered and working."""
        response = client.get("/testuser/badges")
        assert response.status_code != 404
        assert response.status_code in [200, 400, 503]  # Valid responses

    def test_user_submissions_endpoint_exists(self, client):
        """Test that user submissions endpoint is registered and working."""
        response = client.get("/testuser/submission")
        assert response.status_code != 404
        assert response.status_code in [200, 400, 503]  # Valid responses

    def test_user_submissions_with_limit(self, client):
        """Test that user submissions endpoint accepts limit parameter."""
        response = client.get("/testuser/submission?limit=10")
        assert response.status_code != 404
        assert response.status_code in [200, 400, 503]  # Valid responses

    def test_user_submissions_invalid_limit(self, client):
        """Test that user submissions endpoint validates limit parameter."""
        # Test limit too high
        response = client.get("/testuser/submission?limit=200")
        assert response.status_code == 400  # Validation error handled by our middleware
        
        # Test limit too low
        response = client.get("/testuser/submission?limit=0")
        assert response.status_code == 400  # Validation error handled by our middleware

    def test_user_calendar_endpoint_exists(self, client):
        """Test that user calendar endpoint is registered and working."""
        response = client.get("/testuser/calendar")
        assert response.status_code != 404
        assert response.status_code in [200, 400, 503]  # Valid responses

    def test_user_calendar_with_year(self, client):
        """Test that user calendar endpoint accepts year parameter."""
        response = client.get("/testuser/calendar?year=2024")
        assert response.status_code != 404
        assert response.status_code in [200, 400, 503]  # Valid responses

    def test_user_calendar_invalid_year(self, client):
        """Test that user calendar endpoint validates year parameter."""
        # Test year too low
        response = client.get("/testuser/calendar?year=1999")
        assert response.status_code == 400  # Validation error handled by our middleware
        
        # Test year too high
        response = client.get("/testuser/calendar?year=2101")
        assert response.status_code == 400  # Validation error handled by our middleware

    def test_all_user_endpoints_registered(self, client):
        """Test that all expected user endpoints are registered."""
        endpoints = [
            "/testuser",
            "/testuser/badges", 
            "/testuser/solved",
            "/testuser/contest",
            "/testuser/contest/history",
            "/testuser/submission",
            "/testuser/acSubmission",
            "/testuser/calendar",
            "/testuser/skill",
            "/testuser/profile",
            "/testuser/language",
            "/testuser/progress"
        ]
        
        for endpoint in endpoints:
            response = client.get(endpoint)
            # Should not be 404 (not found) - endpoints should exist
            assert response.status_code != 404, f"Endpoint {endpoint} not found"
            # Should be valid response codes (200, 400, or 503)
            assert response.status_code in [200, 400, 503], f"Unexpected status {response.status_code} for {endpoint}"

    def test_legacy_endpoints_registered(self, client):
        """Test that legacy endpoints are registered for backward compatibility."""
        legacy_endpoints = [
            "/userProfile/testuser",
            "/skillStats/testuser", 
            "/userProfileUserQuestionProgressV2/testuser",
            "/userContestRankingInfo/testuser"
        ]
        
        for endpoint in legacy_endpoints:
            response = client.get(endpoint)
            # Should not be 404 (not found) - endpoints should exist
            assert response.status_code != 404, f"Legacy endpoint {endpoint} not found"
            # Should be valid response codes (200, 400, or 503)
            assert response.status_code in [200, 400, 503], f"Unexpected status {response.status_code} for {endpoint}"

    @patch('app.services.user_service.UserService.get_user_profile')
    def test_user_profile_success_response(self, mock_get_profile, client, mock_user_data):
        """Test successful user profile response with mocked service."""
        mock_get_profile.return_value = mock_user_data
        
        response = client.get("/testuser")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        assert data["data"]["username"] == "testuser"

    @patch('app.services.user_service.UserService.get_user_profile')
    def test_user_profile_not_found(self, mock_get_profile, client):
        """Test user profile response when user is not found."""
        mock_get_profile.side_effect = ValueError("User 'nonexistent' not found")
        
        response = client.get("/nonexistent")
        assert response.status_code == 400
        
        data = response.json()
        assert data["success"] is False
        assert "User 'nonexistent' not found" in data["details"]

    @patch('app.services.user_service.UserService.get_user_profile')
    def test_user_profile_leetcode_api_error(self, mock_get_profile, client):
        """Test user profile response when LeetCode API fails."""
        mock_get_profile.side_effect = LeetCodeAPIError("LeetCode API is down")
        
        response = client.get("/testuser")
        assert response.status_code == 503
        
        data = response.json()
        assert data["success"] is False
        assert data["error_code"] == "LEETCODE_API_ERROR"

    def test_empty_username_validation(self, client):
        """Test that empty username is handled properly."""
        # FastAPI will handle this as a path parameter, so empty string becomes root
        response = client.get("/")
        # This should hit the root endpoint, not the user profile endpoint
        assert response.status_code == 200
        data = response.json()
        assert "LeetCode FastAPI is running" in data["data"]["message"]

    def test_openapi_documentation_includes_user_routes(self, client):
        """Test that user routes are included in OpenAPI documentation."""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        
        openapi_spec = response.json()
        paths = openapi_spec["paths"]
        
        # Check that some key user endpoints are documented
        assert "/{username}" in paths
        assert "/{username}/badges" in paths
        assert "/{username}/submission" in paths
        assert "/{username}/calendar" in paths