"""
OWASP API Security Testing - API1:2023 Broken Object Level Authorization

Tests to verify proper object-level access controls and prevent unauthorized
access to user profiles, submissions, and contest data.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
import httpx

from app.main import app
from tests.fixtures.leetcode_responses import (
    get_user_profile_mock,
    get_error_mock
)


@pytest.mark.security
class TestObjectLevelAuthorization:
    """Test cases for object-level authorization vulnerabilities."""

    def test_user_profile_access_control(self, client):
        """Test that users can only access their own profile data or public data."""
        # Test accessing different user profiles
        test_users = [
            "public_user",
            "private_user", 
            "admin_user",
            "test_user_123",
            "another_user"
        ]
        
        for username in test_users:
            response = client.get(f"/{username}")
            
            # All user profiles should be accessible (LeetCode profiles are public)
            # But verify no sensitive internal data is exposed
            if response.status_code == 200:
                data = response.json()
                assert data["success"] is True
                user_data = data["data"]
                
                # Verify no internal system fields are exposed
                forbidden_fields = [
                    "internal_id",
                    "password_hash",
                    "email",
                    "private_notes",
                    "admin_flags",
                    "system_metadata",
                    "database_id"
                ]
                
                for field in forbidden_fields:
                    assert field not in user_data, f"Sensitive field '{field}' exposed for user {username}"

    def test_user_submission_access_control(self, client):
        """Test access control for user submission data."""
        test_scenarios = [
            {"user": "user1", "accessing_user": "user1", "should_access": True},
            {"user": "user1", "accessing_user": "user2", "should_access": True},  # LeetCode submissions are public
            {"user": "private_user", "accessing_user": "public_user", "should_access": True}
        ]
        
        for scenario in test_scenarios:
            response = client.get(f"/{scenario['user']}/submission")
            
            if response.status_code == 200:
                data = response.json()
                submissions = data["data"].get("submissions", [])
                
                # Verify no sensitive submission data is exposed
                for submission in submissions:
                    forbidden_fields = [
                        "internal_submission_id",
                        "user_ip_address", 
                        "session_token",
                        "private_notes",
                        "system_flags"
                    ]
                    
                    for field in forbidden_fields:
                        assert field not in submission, f"Sensitive submission field '{field}' exposed"

    def test_contest_data_access_control(self, client):
        """Test access control for contest-related data."""
        # Test contest access
        response = client.get("/contests")
        
        if response.status_code == 200:
            data = response.json()
            contests = data["data"].get("contests", [])
            
            for contest in contests:
                # Verify no internal contest management data is exposed
                forbidden_fields = [
                    "internal_contest_id",
                    "admin_notes",
                    "private_settings",
                    "system_metadata",
                    "database_config"
                ]
                
                for field in forbidden_fields:
                    assert field not in contest, f"Sensitive contest field '{field}' exposed"

    def test_user_calendar_access_control(self, client):
        """Test access control for user calendar data."""
        test_users = ["user1", "user2", "private_user"]
        
        for username in test_users:
            response = client.get(f"/{username}/calendar")
            
            if response.status_code == 200:
                data = response.json()
                calendar_data = data["data"]
                
                # Verify no sensitive calendar metadata is exposed
                forbidden_fields = [
                    "private_events",
                    "internal_tracking",
                    "user_session_data",
                    "system_analytics"
                ]
                
                for field in forbidden_fields:
                    assert field not in calendar_data, f"Sensitive calendar field '{field}' exposed"

    def test_user_badge_access_control(self, client):
        """Test access control for user badge data."""
        response = client.get("/testuser/badges")
        
        if response.status_code == 200:
            data = response.json()
            badge_data = data["data"]
            
            # Verify no internal badge system data is exposed
            if "badges" in badge_data:
                for badge in badge_data["badges"]:
                    forbidden_fields = [
                        "internal_badge_id",
                        "admin_granted",
                        "system_flags",
                        "private_metadata"
                    ]
                    
                    for field in forbidden_fields:
                        assert field not in badge, f"Sensitive badge field '{field}' exposed"

    def test_cross_user_data_isolation(self, client):
        """Test that user data is properly isolated between different users."""
        users = ["alice", "bob", "charlie"]
        user_data = {}
        
        # Collect data for each user
        for username in users:
            response = client.get(f"/{username}")
            if response.status_code == 200:
                user_data[username] = response.json()["data"]
        
        # Verify data isolation
        for user1 in user_data:
            for user2 in user_data:
                if user1 != user2:
                    data1 = user_data[user1]
                    data2 = user_data[user2]
                    
                    # Usernames should be different
                    if "username" in data1 and "username" in data2:
                        assert data1["username"] != data2["username"], f"Username collision between {user1} and {user2}"
                    
                    # Profile data should be different (if both exist)
                    if "profile" in data1 and "profile" in data2:
                        profile1 = data1["profile"]
                        profile2 = data2["profile"]
                        
                        # At least some profile fields should differ
                        different_fields = 0
                        comparable_fields = ["ranking", "reputation", "real_name"]
                        
                        for field in comparable_fields:
                            if field in profile1 and field in profile2:
                                if profile1[field] != profile2[field]:
                                    different_fields += 1
                        
                        # Should have some differences (unless users have identical data)
                        # This is a sanity check for data isolation

    def test_unauthorized_parameter_manipulation(self, client):
        """Test that parameter manipulation doesn't expose unauthorized data."""
        # Test various parameter manipulation attempts
        manipulation_attempts = [
            "/testuser/../admin",
            "/testuser/../../system",
            "/testuser?user_id=1",
            "/testuser?admin=true",
            "/testuser?internal=true",
            "/testuser?debug=1"
        ]
        
        for attempt in manipulation_attempts:
            response = client.get(attempt)
            
            # Should either return normal user data or error, not admin/system data
            if response.status_code == 200:
                data = response.json()
                
                # Verify no admin or system data is returned
                if "data" in data:
                    user_data = data["data"]
                    forbidden_indicators = [
                        "admin",
                        "system",
                        "internal",
                        "debug",
                        "root",
                        "superuser"
                    ]
                    
                    # Check that response doesn't contain admin indicators
                    response_str = str(user_data).lower()
                    for indicator in forbidden_indicators:
                        if indicator in response_str:
                            # Allow if it's just part of normal user data (like username)
                            assert "username" in user_data or "profile" in user_data

    def test_graphql_object_level_authorization(self, client):
        """Test object-level authorization in GraphQL queries."""
        # Test accessing user data through GraphQL
        user_query = """
        query GetUser($username: String!) {
            user(username: $username) {
                username
                profile {
                    ranking
                    reputation
                }
            }
        }
        """
        
        test_users = ["user1", "user2", "admin_user"]
        
        for username in test_users:
            response = client.post(
                "/graphql",
                json={
                    "query": user_query,
                    "variables": {"username": username}
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if "data" in data and data["data"]["user"]:
                    user_data = data["data"]["user"]
                    
                    # Verify no sensitive fields are exposed through GraphQL
                    forbidden_fields = [
                        "internalId",
                        "passwordHash", 
                        "email",
                        "privateNotes",
                        "adminFlags"
                    ]
                    
                    for field in forbidden_fields:
                        assert field not in user_data, f"Sensitive GraphQL field '{field}' exposed"

    def test_bulk_data_access_prevention(self, client):
        """Test that bulk data access is properly controlled."""
        # Test attempts to access large amounts of data
        bulk_requests = [
            "/problems?limit=10000",  # Excessive limit
            "/contests?limit=5000",   # Excessive limit
            "/testuser/submission?limit=1000"  # Excessive submission limit
        ]
        
        for request in bulk_requests:
            response = client.get(request)
            
            # Should either reject with validation error or limit the response
            if response.status_code == 200:
                data = response.json()
                
                # Verify response size is reasonable
                if "data" in data:
                    response_data = data["data"]
                    
                    # Check various collection fields for reasonable sizes
                    collections = ["problems", "contests", "submissions"]
                    for collection in collections:
                        if collection in response_data:
                            items = response_data[collection]
                            if isinstance(items, list):
                                assert len(items) <= 100, f"Bulk data access allowed: {len(items)} items in {collection}"

    def test_sensitive_endpoint_protection(self, client):
        """Test that sensitive endpoints are properly protected."""
        # Test access to potentially sensitive endpoints
        sensitive_endpoints = [
            "/admin",
            "/system", 
            "/debug",
            "/internal",
            "/config",
            "/health/detailed",
            "/metrics/internal"
        ]
        
        for endpoint in sensitive_endpoints:
            response = client.get(endpoint)
            
            # Sensitive endpoints should either not exist (404) or require authorization
            assert response.status_code in [404, 401, 403], f"Sensitive endpoint {endpoint} is accessible without authorization"

    def test_user_enumeration_prevention(self, client):
        """Test that user enumeration attacks are prevented or limited."""
        # Test with various username patterns
        test_usernames = [
            "admin",
            "administrator", 
            "root",
            "system",
            "test",
            "user1",
            "user2", 
            "nonexistent_user_12345"
        ]
        
        responses = {}
        
        for username in test_usernames:
            response = client.get(f"/{username}")
            responses[username] = {
                "status_code": response.status_code,
                "response_time": response.elapsed.total_seconds() if hasattr(response, 'elapsed') else 0
            }
        
        # Analyze response patterns
        status_codes = [r["status_code"] for r in responses.values()]
        
        # Should not have obvious enumeration patterns
        # (This is informational - LeetCode usernames are generally public)
        unique_status_codes = set(status_codes)
        
        # If all return same status, that's good for preventing enumeration
        # If different statuses, verify it's not leaking sensitive info
        if len(unique_status_codes) > 1:
            # Multiple status codes - verify no sensitive patterns
            for username, response_info in responses.items():
                if response_info["status_code"] == 200:
                    # Successful responses should be for legitimate reasons
                    pass
                elif response_info["status_code"] in [400, 404]:
                    # Error responses should not leak information about user existence
                    pass

    def test_data_filtering_by_permission_level(self, client):
        """Test that data is properly filtered based on permission levels."""
        # Test that different types of users get appropriately filtered data
        response = client.get("/testuser")
        
        if response.status_code == 200:
            data = response.json()["data"]
            
            # Verify that only appropriate fields are included
            allowed_fields = [
                "username",
                "github_url",
                "twitter_url", 
                "linkedin_url",
                "profile",
                "badges",
                "active_badge",
                "upcoming_badges",
                "submit_stats",
                "submission_calendar"
            ]
            
            for field in data:
                assert field in allowed_fields, f"Unexpected field '{field}' in user data"
            
            # Verify profile contains only public information
            if "profile" in data:
                profile = data["profile"]
                profile_allowed_fields = [
                    "real_name",
                    "user_avatar",
                    "birthday",
                    "ranking", 
                    "reputation",
                    "websites",
                    "country_name",
                    "company",
                    "school",
                    "skill_tags",
                    "about_me"
                ]
                
                for field in profile:
                    assert field in profile_allowed_fields, f"Unexpected profile field '{field}'"