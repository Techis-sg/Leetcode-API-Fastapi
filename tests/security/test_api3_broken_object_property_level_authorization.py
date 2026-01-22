"""
OWASP API Security Testing - API3:2023 Broken Object Property Level Authorization

Tests for excessive data exposure in API responses, proper filtering of sensitive
user data based on permissions, and GraphQL field-level authorization.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
import json

from app.main import app


@pytest.mark.security
class TestObjectPropertyLevelAuthorization:
    """Test cases for object property level authorization vulnerabilities."""

    def test_user_profile_data_exposure(self, client):
        """Test that user profile data doesn't expose excessive information."""
        response = client.get("/testuser")
        
        if response.status_code == 200:
            data = response.json()["data"]
            
            # Define allowed public fields for user profiles
            allowed_user_fields = {
                "username", "github_url", "twitter_url", "linkedin_url",
                "profile", "badges", "active_badge", "upcoming_badges", 
                "submit_stats", "submission_calendar"
            }
            
            # Check that only allowed fields are present
            for field in data.keys():
                assert field in allowed_user_fields, f"Excessive data exposure: unexpected field '{field}'"
            
            # Check profile sub-object for excessive data
            if "profile" in data:
                profile = data["profile"]
                allowed_profile_fields = {
                    "real_name", "user_avatar", "birthday", "ranking", 
                    "reputation", "websites", "country_name", "company", 
                    "school", "skill_tags", "about_me"
                }
                
                for field in profile.keys():
                    assert field in allowed_profile_fields, f"Excessive profile data exposure: unexpected field '{field}'"
            
            # Verify no internal system fields are exposed
            forbidden_fields = {
                "password", "password_hash", "email", "phone", "ssn",
                "internal_id", "database_id", "created_at", "updated_at",
                "last_login", "ip_address", "session_token", "api_key",
                "admin_notes", "system_flags", "private_data"
            }
            
            data_str = json.dumps(data).lower()
            for field in forbidden_fields:
                assert field not in data_str, f"Sensitive field '{field}' exposed in user data"

    def test_user_submission_data_filtering(self, client):
        """Test that user submission data is properly filtered."""
        response = client.get("/testuser/submission")
        
        if response.status_code == 200:
            data = response.json()["data"]
            
            if "submissions" in data:
                submissions = data["submissions"]
                
                for submission in submissions:
                    # Define allowed submission fields
                    allowed_submission_fields = {
                        "id", "title", "title_slug", "timestamp", 
                        "status_display", "lang", "runtime", "memory",
                        "url", "is_pending", "submission_id"
                    }
                    
                    for field in submission.keys():
                        assert field in allowed_submission_fields, f"Excessive submission data: unexpected field '{field}'"
                    
                    # Verify no sensitive submission data is exposed
                    forbidden_submission_fields = {
                        "source_code", "user_ip", "session_id", "internal_id",
                        "judge_info", "system_metadata", "private_notes"
                    }
                    
                    submission_str = json.dumps(submission).lower()
                    for field in forbidden_submission_fields:
                        assert field not in submission_str, f"Sensitive submission field '{field}' exposed"

    def test_contest_data_property_filtering(self, client):
        """Test that contest data properties are properly filtered."""
        response = client.get("/contests")
        
        if response.status_code == 200:
            data = response.json()["data"]
            
            if "contests" in data:
                contests = data["contests"]
                
                for contest in contests:
                    # Define allowed contest fields
                    allowed_contest_fields = {
                        "contest_id", "title", "title_slug", "start_time",
                        "duration", "is_virtual", "is_private", "description",
                        "card_img", "origin_start_time", "company_logo"
                    }
                    
                    for field in contest.keys():
                        assert field in allowed_contest_fields, f"Excessive contest data: unexpected field '{field}'"
                    
                    # Verify no internal contest management data is exposed
                    forbidden_contest_fields = {
                        "internal_settings", "admin_notes", "judge_config",
                        "system_metadata", "private_config", "database_id"
                    }
                    
                    contest_str = json.dumps(contest).lower()
                    for field in forbidden_contest_fields:
                        assert field not in contest_str, f"Sensitive contest field '{field}' exposed"

    def test_problem_data_property_filtering(self, client):
        """Test that problem data properties are properly filtered."""
        response = client.get("/dailyProblem")
        
        if response.status_code == 200:
            data = response.json()["data"]
            
            if "question" in data:
                question = data["question"]
                
                # Define allowed problem fields
                allowed_problem_fields = {
                    "question_id", "question_frontend_id", "title", "title_slug",
                    "content", "difficulty", "likes", "dislikes", "is_paid_only",
                    "topic_tags", "code_snippets", "hints", "similar_questions",
                    "example_testcases", "constraints", "follow_up"
                }
                
                for field in question.keys():
                    assert field in allowed_problem_fields, f"Excessive problem data: unexpected field '{field}'"
                
                # Verify no internal problem management data is exposed
                forbidden_problem_fields = {
                    "internal_solution", "test_cases", "judge_config",
                    "admin_notes", "creation_metadata", "system_flags"
                }
                
                question_str = json.dumps(question).lower()
                for field in forbidden_problem_fields:
                    assert field not in question_str, f"Sensitive problem field '{field}' exposed"

    def test_graphql_field_level_authorization(self, client):
        """Test GraphQL field-level authorization and data filtering."""
        # Test user query with all possible fields
        user_query = """
        query GetUser($username: String!) {
            user(username: $username) {
                username
                githubUrl
                twitterUrl
                linkedinUrl
                profile {
                    realName
                    userAvatar
                    birthday
                    ranking
                    reputation
                    websites
                    countryName
                    company
                    school
                    skillTags
                    aboutMe
                }
                badges {
                    name
                    icon
                    displayName
                    creationDate
                }
                activeBadge {
                    name
                    icon
                    displayName
                }
                submitStats {
                    difficulty
                    count
                    submissions
                }
            }
        }
        """
        
        response = client.post(
            "/graphql",
            json={
                "query": user_query,
                "variables": {"username": "testuser"}
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            
            if "data" in data and data["data"]["user"]:
                user = data["data"]["user"]
                
                # Verify no forbidden fields are accessible through GraphQL
                forbidden_graphql_fields = [
                    "password", "passwordHash", "email", "phone",
                    "internalId", "databaseId", "sessionToken", "apiKey",
                    "adminNotes", "systemFlags", "privateData"
                ]
                
                user_str = json.dumps(user).lower()
                for field in forbidden_graphql_fields:
                    field_lower = field.lower()
                    assert field_lower not in user_str, f"Forbidden GraphQL field '{field}' accessible"

    def test_graphql_introspection_security(self, client):
        """Test that GraphQL introspection doesn't expose sensitive schema information."""
        introspection_query = """
        query IntrospectionQuery {
            __schema {
                types {
                    name
                    fields {
                        name
                        description
                    }
                }
            }
        }
        """
        
        response = client.post(
            "/graphql",
            json={"query": introspection_query}
        )
        
        if response.status_code == 200:
            data = response.json()
            
            if "data" in data and "__schema" in data["data"]:
                schema = data["data"]["__schema"]
                types = schema.get("types", [])
                
                # Check that no sensitive types or fields are exposed in schema
                for type_def in types:
                    type_name = type_def.get("name", "").lower()
                    
                    # Verify no internal types are exposed
                    forbidden_type_names = [
                        "internal", "admin", "system", "private", 
                        "secret", "password", "auth", "session"
                    ]
                    
                    for forbidden in forbidden_type_names:
                        assert forbidden not in type_name, f"Sensitive type '{type_name}' exposed in schema"
                    
                    # Check fields within types
                    fields = type_def.get("fields", [])
                    if fields:
                        for field in fields:
                            field_name = field.get("name", "").lower()
                            
                            forbidden_field_names = [
                                "password", "secret", "token", "key",
                                "internal", "admin", "system", "private"
                            ]
                            
                            for forbidden in forbidden_field_names:
                                if forbidden in field_name:
                                    # Allow if it's a legitimate public field
                                    allowed_exceptions = [
                                        "publickey", "apikey" # if these are meant to be public
                                    ]
                                    if field_name not in allowed_exceptions:
                                        assert False, f"Sensitive field '{field_name}' exposed in schema"

    def test_nested_object_property_filtering(self, client):
        """Test that nested objects have proper property filtering."""
        response = client.get("/testuser")
        
        if response.status_code == 200:
            data = response.json()["data"]
            
            # Test nested badge objects
            if "badges" in data:
                badges = data["badges"]
                for badge in badges:
                    allowed_badge_fields = {
                        "name", "icon", "display_name", "creation_date", "description"
                    }
                    
                    for field in badge.keys():
                        assert field in allowed_badge_fields, f"Excessive badge data: unexpected field '{field}'"
            
            # Test nested submit_stats objects
            if "submit_stats" in data:
                submit_stats = data["submit_stats"]
                if isinstance(submit_stats, dict):
                    for category, stats in submit_stats.items():
                        if isinstance(stats, list):
                            for stat in stats:
                                allowed_stat_fields = {
                                    "difficulty", "count", "submissions"
                                }
                                
                                for field in stat.keys():
                                    assert field in allowed_stat_fields, f"Excessive stat data: unexpected field '{field}'"

    def test_conditional_field_exposure(self, client):
        """Test that fields are conditionally exposed based on context."""
        # Test different user scenarios
        test_users = ["public_user", "private_user", "premium_user"]
        
        for username in test_users:
            response = client.get(f"/{username}")
            
            if response.status_code == 200:
                data = response.json()["data"]
                
                # All users should have same field structure (public API)
                # But verify no user-specific sensitive data leaks
                
                if "profile" in data:
                    profile = data["profile"]
                    
                    # Check that personal information is appropriately handled
                    if "birthday" in profile and profile["birthday"]:
                        # Birthday should be properly formatted, not raw database value
                        birthday = profile["birthday"]
                        assert isinstance(birthday, str), "Birthday should be string format"
                        
                        # Should not expose full timestamp or internal format
                        forbidden_birthday_patterns = [
                            "00:00:00", "T", "Z", "UTC", "timestamp"
                        ]
                        
                        for pattern in forbidden_birthday_patterns:
                            assert pattern not in birthday, f"Internal birthday format exposed: {pattern}"

    def test_api_response_consistency(self, client):
        """Test that API responses are consistent and don't leak different data based on requests."""
        # Make multiple requests to same endpoint
        responses = []
        
        for i in range(3):
            response = client.get("/testuser")
            if response.status_code == 200:
                responses.append(response.json()["data"])
        
        if len(responses) > 1:
            # All responses should have same structure
            first_response = responses[0]
            
            for response in responses[1:]:
                # Should have same top-level fields
                assert set(first_response.keys()) == set(response.keys()), "Inconsistent response structure"
                
                # Core fields should be identical
                if "username" in first_response and "username" in response:
                    assert first_response["username"] == response["username"], "Inconsistent username data"

    def test_parameter_based_data_exposure(self, client):
        """Test that URL parameters don't cause excessive data exposure."""
        # Test with various parameters that might trigger different data exposure
        parameter_tests = [
            "/testuser?debug=1",
            "/testuser?admin=true", 
            "/testuser?internal=1",
            "/testuser?full=true",
            "/testuser?detailed=1",
            "/testuser?include_private=true"
        ]
        
        for test_url in parameter_tests:
            response = client.get(test_url)
            
            if response.status_code == 200:
                data = response.json()["data"]
                
                # Should not expose additional sensitive data based on parameters
                forbidden_debug_fields = [
                    "debug_info", "internal_data", "admin_data", 
                    "system_info", "database_queries", "performance_metrics"
                ]
                
                data_str = json.dumps(data).lower()
                for field in forbidden_debug_fields:
                    assert field not in data_str, f"Debug parameter exposed sensitive field: {field}"

    def test_error_response_data_exposure(self, client):
        """Test that error responses don't expose sensitive information."""
        # Trigger various error conditions
        error_scenarios = [
            "/nonexistent_user_12345",
            "/testuser/submission?limit=invalid",
            "/testuser/calendar?year=invalid"
        ]
        
        for scenario in error_scenarios:
            response = client.get(scenario)
            
            if response.status_code >= 400:
                try:
                    data = response.json()
                    
                    # Error responses should not expose sensitive system information
                    forbidden_error_info = [
                        "database", "sql", "connection", "server", "internal",
                        "stack_trace", "file_path", "system_path", "config"
                    ]
                    
                    error_str = json.dumps(data).lower()
                    for info in forbidden_error_info:
                        assert info not in error_str, f"Error response exposed sensitive info: {info}"
                        
                except ValueError:
                    # Non-JSON error response is acceptable
                    pass

    def test_bulk_data_property_filtering(self, client):
        """Test property filtering in bulk data responses."""
        response = client.get("/problems?limit=10")
        
        if response.status_code == 200:
            data = response.json()["data"]
            
            if "problems" in data:
                problems = data["problems"]
                
                for problem in problems:
                    # Each problem should have consistent property filtering
                    allowed_problem_fields = {
                        "question_id", "question_frontend_id", "title", "title_slug",
                        "difficulty", "likes", "dislikes", "is_paid_only", "topic_tags"
                    }
                    
                    for field in problem.keys():
                        assert field in allowed_problem_fields, f"Excessive bulk problem data: unexpected field '{field}'"
                    
                    # Verify no internal problem data in bulk response
                    problem_str = json.dumps(problem).lower()
                    forbidden_bulk_fields = [
                        "content", "solution", "test_cases", "internal"
                    ]
                    
                    for field in forbidden_bulk_fields:
                        # Content might be acceptable in some contexts
                        if field == "content":
                            continue
                        assert field not in problem_str, f"Sensitive bulk field '{field}' exposed"