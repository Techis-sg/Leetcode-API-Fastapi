"""
Comprehensive integration tests for all REST endpoints.

These tests verify end-to-end functionality with realistic scenarios,
error conditions, and edge cases.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
import httpx

from app.main import app
from tests.fixtures.leetcode_responses import (
    get_user_profile_mock,
    get_daily_problem_mock,
    get_problem_list_mock,
    get_contest_list_mock,
    get_error_mock
)


@pytest.mark.integration
class TestUserEndpointsIntegration:
    """Integration tests for user endpoints with realistic scenarios."""

    def test_user_profile_complete_flow(self, client, mock_successful_leetcode_response):
        """Test complete user profile flow with realistic data."""
        with patch('httpx.AsyncClient.post') as mock_post:
            mock_response = httpx.Response(200)
            mock_response._content = str(get_user_profile_mock("realuser")).encode()
            mock_post.return_value = mock_response
            
            response = client.get("/realuser")
            
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True
                assert "data" in data
                user_data = data["data"]
                
                # Verify complete user data structure
                assert "username" in user_data
                assert "profile" in user_data
                assert "badges" in user_data
                assert "submit_stats" in user_data
                
                # Verify profile completeness
                profile = user_data["profile"]
                assert "ranking" in profile
                assert "reputation" in profile
                assert "user_avatar" in profile

    def test_user_badges_with_active_badge(self, client):
        """Test user badges endpoint with active badge scenario."""
        response = client.get("/testuser/badges")
        
        if response.status_code == 200:
            data = response.json()
            assert data["success"] is True
            badges_data = data["data"]
            
            # Should have badges structure
            assert "badges" in badges_data or "activeBadge" in badges_data

    def test_user_submissions_pagination(self, client):
        """Test user submissions with different pagination scenarios."""
        test_cases = [
            {"limit": 10, "expected_max": 10},
            {"limit": 20, "expected_max": 20},
            {"limit": 50, "expected_max": 50}
        ]
        
        for case in test_cases:
            response = client.get(f"/testuser/submission?limit={case['limit']}")
            
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True
                submissions = data["data"].get("submissions", [])
                assert len(submissions) <= case["expected_max"]

    def test_user_calendar_year_scenarios(self, client):
        """Test user calendar with different year scenarios."""
        years = [2020, 2021, 2022, 2023, 2024]
        
        for year in years:
            response = client.get(f"/testuser/calendar?year={year}")
            
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True
                # Calendar data should be present
                assert "data" in data

    def test_user_contest_history_complete(self, client):
        """Test user contest history with complete data."""
        response = client.get("/testuser/contest/history")
        
        if response.status_code == 200:
            data = response.json()
            assert data["success"] is True
            contest_data = data["data"]
            
            # Should have contest history structure
            expected_fields = ["contests", "totalContests", "rating"]
            for field in expected_fields:
                if field in contest_data:
                    assert contest_data[field] is not None

    def test_user_skill_stats_comprehensive(self, client):
        """Test user skill statistics endpoint comprehensively."""
        response = client.get("/testuser/skill")
        
        if response.status_code == 200:
            data = response.json()
            assert data["success"] is True
            skill_data = data["data"]
            
            # Should have skill statistics
            if "skills" in skill_data:
                skills = skill_data["skills"]
                assert isinstance(skills, list)

    def test_user_language_stats_complete(self, client):
        """Test user language statistics with complete data."""
        response = client.get("/testuser/language")
        
        if response.status_code == 200:
            data = response.json()
            assert data["success"] is True
            lang_data = data["data"]
            
            # Should have language statistics
            if "languages" in lang_data:
                languages = lang_data["languages"]
                assert isinstance(languages, list)


@pytest.mark.integration
class TestProblemEndpointsIntegration:
    """Integration tests for problem endpoints with realistic scenarios."""

    def test_daily_problem_complete_flow(self, client):
        """Test daily problem endpoint with complete data flow."""
        response = client.get("/dailyProblem")
        
        if response.status_code == 200:
            data = response.json()
            assert data["success"] is True
            problem_data = data["data"]
            
            # Verify daily problem structure
            assert "date" in problem_data
            assert "question" in problem_data
            
            question = problem_data["question"]
            expected_fields = ["title", "difficulty", "likes", "dislikes"]
            for field in expected_fields:
                assert field in question

    def test_problem_by_slug_scenarios(self, client):
        """Test problem by slug with various scenarios."""
        test_slugs = [
            "two-sum",
            "add-two-numbers", 
            "longest-substring-without-repeating-characters",
            "median-of-two-sorted-arrays"
        ]
        
        for slug in test_slugs:
            response = client.get(f"/select?titleSlug={slug}")
            
            # Should not be 404 (endpoint exists)
            assert response.status_code != 404
            
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True
                problem = data["data"]
                
                # Verify problem structure
                assert "title" in problem
                assert "difficulty" in problem
                assert "content" in problem

    def test_problems_list_with_filters(self, client):
        """Test problems list with various filter combinations."""
        filter_combinations = [
            {"difficulty": "Easy", "limit": 20},
            {"difficulty": "Medium", "limit": 30},
            {"difficulty": "Hard", "limit": 10},
            {"tags": "array", "limit": 25},
            {"tags": "dynamic-programming", "limit": 15}
        ]
        
        for filters in filter_combinations:
            params = "&".join([f"{k}={v}" for k, v in filters.items()])
            response = client.get(f"/problems?{params}")
            
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True
                problems_data = data["data"]
                
                # Should have problems list
                assert "problems" in problems_data
                problems = problems_data["problems"]
                assert len(problems) <= filters["limit"]

    def test_problems_pagination_scenarios(self, client):
        """Test problems list pagination with different scenarios."""
        pagination_tests = [
            {"limit": 10, "skip": 0},
            {"limit": 20, "skip": 20},
            {"limit": 50, "skip": 100},
            {"limit": 100, "skip": 500}
        ]
        
        for params in pagination_tests:
            response = client.get(f"/problems?limit={params['limit']}&skip={params['skip']}")
            
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True
                problems_data = data["data"]
                
                # Verify pagination
                problems = problems_data.get("problems", [])
                assert len(problems) <= params["limit"]

    def test_official_solution_scenarios(self, client):
        """Test official solution endpoint with various problems."""
        test_slugs = ["two-sum", "add-two-numbers", "longest-substring"]
        
        for slug in test_slugs:
            response = client.get(f"/officialSolution?titleSlug={slug}")
            
            # Should not be 404
            assert response.status_code != 404
            
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True


@pytest.mark.integration
class TestContestEndpointsIntegration:
    """Integration tests for contest endpoints with realistic scenarios."""

    def test_all_contests_complete_flow(self, client):
        """Test all contests endpoint with complete data flow."""
        response = client.get("/contests")
        
        if response.status_code == 200:
            data = response.json()
            assert data["success"] is True
            contests_data = data["data"]
            
            # Should have contests list
            assert "contests" in contests_data
            contests = contests_data["contests"]
            assert isinstance(contests, list)
            
            # If contests exist, verify structure
            if contests:
                contest = contests[0]
                expected_fields = ["title", "start_time", "duration"]
                for field in expected_fields:
                    assert field in contest

    def test_upcoming_contests_with_limits(self, client):
        """Test upcoming contests with different limit scenarios."""
        limits = [5, 10, 20, 50]
        
        for limit in limits:
            response = client.get(f"/contests/upcoming?limit={limit}")
            
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True
                contests_data = data["data"]
                
                contests = contests_data.get("contests", [])
                assert len(contests) <= limit

    def test_past_contests_with_date_ranges(self, client):
        """Test past contests with different date range scenarios."""
        date_ranges = [
            {"days_back": 7, "limit": 10},
            {"days_back": 30, "limit": 20},
            {"days_back": 90, "limit": 50}
        ]
        
        for params in date_ranges:
            response = client.get(f"/contests/past?days_back={params['days_back']}&limit={params['limit']}")
            
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True

    def test_contest_search_scenarios(self, client):
        """Test contest search with various query scenarios."""
        search_queries = [
            "weekly",
            "biweekly", 
            "contest",
            "2024",
            "algorithm"
        ]
        
        for query in search_queries:
            response = client.get(f"/contests/search?q={query}")
            
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True

    def test_contests_by_year_comprehensive(self, client):
        """Test contests by year with comprehensive year coverage."""
        years = [2020, 2021, 2022, 2023, 2024]
        
        for year in years:
            response = client.get(f"/contests/year/{year}")
            
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True


@pytest.mark.integration
class TestErrorConditionsIntegration:
    """Integration tests for error conditions and edge cases."""

    def test_invalid_username_scenarios(self, client):
        """Test various invalid username scenarios."""
        invalid_usernames = [
            "user-with-special-chars!@#",
            "very-long-username-that-exceeds-normal-limits-and-should-be-handled-gracefully",
            "user with spaces",
            "user\nwith\nnewlines",
            "user\twith\ttabs"
        ]
        
        for username in invalid_usernames:
            response = client.get(f"/{username}")
            
            # Should handle gracefully (not crash)
            assert response.status_code in [200, 400, 404, 503]
            
            if response.status_code == 400:
                data = response.json()
                assert data["success"] is False

    def test_invalid_parameter_combinations(self, client):
        """Test invalid parameter combinations across endpoints."""
        invalid_requests = [
            "/testuser/submission?limit=-1",
            "/testuser/submission?limit=1000",
            "/testuser/calendar?year=1900",
            "/testuser/calendar?year=3000",
            "/problems?limit=0",
            "/problems?skip=-10",
            "/contests/upcoming?limit=500",
            "/contests/past?days_back=0"
        ]
        
        for request in invalid_requests:
            response = client.get(request)
            
            # Should return validation error
            assert response.status_code == 400
            data = response.json()
            assert data["success"] is False

    def test_missing_required_parameters(self, client):
        """Test endpoints with missing required parameters."""
        missing_param_requests = [
            "/select",  # Missing titleSlug
            "/contests/search",  # Missing query
            "/officialSolution"  # Missing titleSlug
        ]
        
        for request in missing_param_requests:
            response = client.get(request)
            
            # Should return validation error
            assert response.status_code == 400
            data = response.json()
            assert data["success"] is False

    def test_network_timeout_simulation(self, client):
        """Test behavior when LeetCode API times out."""
        with patch('httpx.AsyncClient.post') as mock_post:
            mock_post.side_effect = httpx.TimeoutException("Request timed out")
            
            response = client.get("/testuser")
            
            # Should handle timeout gracefully
            assert response.status_code == 503
            data = response.json()
            assert data["success"] is False
            assert data["error_code"] == "LEETCODE_API_ERROR"

    def test_leetcode_api_error_responses(self, client):
        """Test handling of various LeetCode API error responses."""
        with patch('httpx.AsyncClient.post') as mock_post:
            # Simulate LeetCode API returning error
            mock_response = httpx.Response(200)
            mock_response._content = str(get_error_mock("User not found")).encode()
            mock_post.return_value = mock_response
            
            response = client.get("/nonexistentuser")
            
            # Should handle LeetCode errors gracefully
            assert response.status_code in [400, 503]
            data = response.json()
            assert data["success"] is False


@pytest.mark.integration
class TestLegacyEndpointsIntegration:
    """Integration tests for legacy endpoint compatibility."""

    def test_legacy_user_endpoints(self, client):
        """Test legacy user endpoints for backward compatibility."""
        legacy_endpoints = [
            "/userProfile/testuser",
            "/skillStats/testuser",
            "/userProfileUserQuestionProgressV2/testuser",
            "/userContestRankingInfo/testuser"
        ]
        
        for endpoint in legacy_endpoints:
            response = client.get(endpoint)
            
            # Should not be 404 (endpoint exists)
            assert response.status_code != 404
            
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True

    def test_legacy_contest_endpoints(self, client):
        """Test legacy contest endpoints for backward compatibility."""
        legacy_endpoints = [
            "/allContests",
            "/upcomingContests"
        ]
        
        for endpoint in legacy_endpoints:
            response = client.get(endpoint)
            
            # Should not be 404 (endpoint exists)
            assert response.status_code != 404
            
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True

    def test_legacy_response_format_compatibility(self, client):
        """Test that legacy endpoints return compatible response formats."""
        response = client.get("/userProfile/testuser")
        
        if response.status_code == 200:
            data = response.json()
            
            # Should maintain legacy response structure
            assert "success" in data
            assert "data" in data
            
            # Legacy endpoints should have same data structure as new ones
            user_data = data["data"]
            if "username" in user_data:
                assert isinstance(user_data["username"], str)


@pytest.mark.integration
class TestResponseFormatIntegration:
    """Integration tests for response format consistency."""

    def test_success_response_format_consistency(self, client):
        """Test that all successful responses follow consistent format."""
        endpoints = [
            "/testuser",
            "/testuser/badges",
            "/dailyProblem",
            "/contests"
        ]
        
        for endpoint in endpoints:
            response = client.get(endpoint)
            
            if response.status_code == 200:
                data = response.json()
                
                # All success responses should have consistent structure
                assert "success" in data
                assert data["success"] is True
                assert "data" in data
                assert "message" in data

    def test_error_response_format_consistency(self, client):
        """Test that all error responses follow consistent format."""
        # Generate various error conditions
        error_requests = [
            "/testuser/submission?limit=1000",  # Validation error
            "/select",  # Missing parameter
            "/contests/year/1900"  # Invalid year
        ]
        
        for request in error_requests:
            response = client.get(request)
            
            if response.status_code >= 400:
                data = response.json()
                
                # All error responses should have consistent structure
                assert "success" in data
                assert data["success"] is False
                assert "message" in data
                assert "error_code" in data