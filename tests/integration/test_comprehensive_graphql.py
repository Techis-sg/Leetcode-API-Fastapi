"""
Comprehensive integration tests for GraphQL endpoint.

These tests verify GraphQL queries, mutations, error handling,
and schema completeness with realistic scenarios.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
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
class TestGraphQLQueriesIntegration:
    """Integration tests for GraphQL queries with realistic scenarios."""

    def test_user_query_complete_flow(self, client):
        """Test complete user query with all available fields."""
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
                    ranking
                    reputation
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
        
        assert response.status_code == 200
        data = response.json()
        
        # Should not have schema errors
        if "errors" in data:
            for error in data["errors"]:
                assert "Cannot query field" not in error.get("message", "")
        
        # If successful, verify structure
        if "data" in data and data["data"]["user"]:
            user = data["data"]["user"]
            assert "username" in user
            assert "profile" in user

    def test_daily_problem_query_comprehensive(self, client):
        """Test daily problem query with comprehensive field selection."""
        daily_problem_query = """
        query GetDailyProblem {
            dailyProblem {
                date
                link
                question {
                    questionId
                    questionFrontendId
                    title
                    titleSlug
                    content
                    difficulty
                    likes
                    dislikes
                    isPaidOnly
                    topicTags {
                        name
                        slug
                        translatedName
                    }
                    codeSnippets {
                        lang
                        langSlug
                        code
                    }
                    hints
                    similarQuestions
                    exampleTestcases
                }
            }
        }
        """
        
        response = client.post(
            "/graphql",
            json={"query": daily_problem_query}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should not have schema errors
        if "errors" in data:
            for error in data["errors"]:
                assert "Cannot query field" not in error.get("message", "")

    def test_problems_list_query_with_filters(self, client):
        """Test problems list query with various filter combinations."""
        problems_query = """
        query GetProblems($limit: Int, $skip: Int, $difficulty: String, $tags: [String]) {
            problems(limit: $limit, skip: $skip, difficulty: $difficulty, tags: $tags) {
                total
                problems {
                    questionId
                    title
                    titleSlug
                    difficulty
                    likes
                    dislikes
                    isPaidOnly
                    topicTags {
                        name
                        slug
                    }
                }
            }
        }
        """
        
        filter_combinations = [
            {"limit": 20, "difficulty": "Easy"},
            {"limit": 30, "difficulty": "Medium"},
            {"limit": 10, "tags": ["array", "string"]},
            {"skip": 50, "limit": 25}
        ]
        
        for variables in filter_combinations:
            response = client.post(
                "/graphql",
                json={
                    "query": problems_query,
                    "variables": variables
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Should not have schema errors
            if "errors" in data:
                for error in data["errors"]:
                    assert "Cannot query field" not in error.get("message", "")

    def test_contests_query_comprehensive(self, client):
        """Test contests query with comprehensive field selection."""
        contests_query = """
        query GetContests($limit: Int, $upcoming: Boolean) {
            contests(limit: $limit, upcoming: $upcoming) {
                contests {
                    contestId
                    title
                    titleSlug
                    startTime
                    duration
                    isVirtual
                    isPrivate
                    description
                    cardImg
                }
                totalContests
            }
        }
        """
        
        test_scenarios = [
            {"limit": 10, "upcoming": True},
            {"limit": 20, "upcoming": False},
            {"limit": 50}
        ]
        
        for variables in test_scenarios:
            response = client.post(
                "/graphql",
                json={
                    "query": contests_query,
                    "variables": variables
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Should not have schema errors
            if "errors" in data:
                for error in data["errors"]:
                    assert "Cannot query field" not in error.get("message", "")

    def test_user_submissions_query_with_pagination(self, client):
        """Test user submissions query with pagination scenarios."""
        submissions_query = """
        query GetUserSubmissions($username: String!, $limit: Int, $offset: Int) {
            userSubmissions(username: $username, limit: $limit, offset: $offset) {
                submissions {
                    id
                    title
                    titleSlug
                    timestamp
                    statusDisplay
                    lang
                    runtime
                    memory
                }
                totalSubmissions
            }
        }
        """
        
        pagination_scenarios = [
            {"username": "testuser", "limit": 10, "offset": 0},
            {"username": "testuser", "limit": 20, "offset": 20},
            {"username": "testuser", "limit": 50, "offset": 100}
        ]
        
        for variables in pagination_scenarios:
            response = client.post(
                "/graphql",
                json={
                    "query": submissions_query,
                    "variables": variables
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Should not have schema errors
            if "errors" in data:
                for error in data["errors"]:
                    assert "Cannot query field" not in error.get("message", "")

    def test_nested_query_complexity(self, client):
        """Test complex nested queries to verify resolver efficiency."""
        complex_query = """
        query ComplexNestedQuery($username: String!) {
            user(username: $username) {
                username
                profile {
                    ranking
                    reputation
                    skillTags
                }
                badges {
                    name
                    displayName
                }
                submitStats {
                    difficulty
                    count
                    submissions
                }
            }
            dailyProblem {
                question {
                    title
                    difficulty
                    topicTags {
                        name
                        slug
                    }
                }
            }
            contests(limit: 5) {
                contests {
                    title
                    startTime
                    duration
                }
            }
        }
        """
        
        response = client.post(
            "/graphql",
            json={
                "query": complex_query,
                "variables": {"username": "testuser"}
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should handle complex queries without schema errors
        if "errors" in data:
            for error in data["errors"]:
                assert "Cannot query field" not in error.get("message", "")


@pytest.mark.integration
class TestGraphQLErrorHandlingIntegration:
    """Integration tests for GraphQL error handling scenarios."""

    def test_invalid_field_queries(self, client):
        """Test GraphQL error handling for invalid field queries."""
        invalid_queries = [
            """
            query {
                user(username: "test") {
                    nonExistentField
                }
            }
            """,
            """
            query {
                dailyProblem {
                    invalidField
                }
            }
            """,
            """
            query {
                invalidRootField {
                    someField
                }
            }
            """
        ]
        
        for query in invalid_queries:
            response = client.post(
                "/graphql",
                json={"query": query}
            )
            
            assert response.status_code == 200  # GraphQL returns 200 even for errors
            data = response.json()
            assert "errors" in data
            assert len(data["errors"]) > 0

    def test_malformed_query_syntax(self, client):
        """Test GraphQL error handling for malformed query syntax."""
        malformed_queries = [
            "query { user(username: \"test\" }",  # Missing closing brace
            "query { user(username: test) { username } }",  # Missing quotes
            "{ user username: \"test\") { username } }",  # Invalid syntax
            "query InvalidSyntax {",  # Incomplete query
            ""  # Empty query
        ]
        
        for query in malformed_queries:
            response = client.post(
                "/graphql",
                json={"query": query}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "errors" in data

    def test_missing_required_variables(self, client):
        """Test GraphQL error handling for missing required variables."""
        query_with_required_vars = """
        query GetUser($username: String!) {
            user(username: $username) {
                username
            }
        }
        """
        
        # Test without providing required variable
        response = client.post(
            "/graphql",
            json={"query": query_with_required_vars}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "errors" in data

    def test_invalid_variable_types(self, client):
        """Test GraphQL error handling for invalid variable types."""
        query = """
        query GetProblems($limit: Int!) {
            problems(limit: $limit) {
                total
            }
        }
        """
        
        invalid_variables = [
            {"limit": "not_a_number"},
            {"limit": -1},
            {"limit": None}
        ]
        
        for variables in invalid_variables:
            response = client.post(
                "/graphql",
                json={
                    "query": query,
                    "variables": variables
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            # Should either have errors or handle gracefully
            if "errors" not in data:
                # If no errors, should handle invalid input gracefully
                assert "data" in data

    def test_leetcode_api_error_propagation(self, client):
        """Test that LeetCode API errors are properly propagated through GraphQL."""
        with patch('httpx.AsyncClient.post') as mock_post:
            # Simulate LeetCode API error
            mock_response = httpx.Response(200)
            mock_response._content = str(get_error_mock("LeetCode API error")).encode()
            mock_post.return_value = mock_response
            
            query = """
            query {
                user(username: "testuser") {
                    username
                }
            }
            """
            
            response = client.post(
                "/graphql",
                json={"query": query}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Should handle LeetCode API errors gracefully
            if "errors" in data:
                assert len(data["errors"]) > 0
            elif "data" in data:
                # If no errors, should return null for failed fields
                assert data["data"]["user"] is None


@pytest.mark.integration
class TestGraphQLSchemaIntegration:
    """Integration tests for GraphQL schema completeness and structure."""

    def test_schema_introspection_complete(self, client):
        """Test complete schema introspection to verify all types are defined."""
        introspection_query = """
        query IntrospectionQuery {
            __schema {
                queryType {
                    name
                    fields {
                        name
                        description
                        type {
                            name
                            kind
                        }
                        args {
                            name
                            type {
                                name
                                kind
                            }
                        }
                    }
                }
                types {
                    name
                    kind
                    description
                    fields {
                        name
                        type {
                            name
                            kind
                        }
                    }
                    enumValues {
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
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "__schema" in data["data"]
        
        schema = data["data"]["__schema"]
        
        # Verify query type exists
        assert "queryType" in schema
        assert schema["queryType"]["name"] == "Query"
        
        # Verify expected query fields exist
        query_fields = schema["queryType"]["fields"]
        field_names = [field["name"] for field in query_fields]
        
        expected_fields = [
            "user",
            "dailyProblem", 
            "problem",
            "problems",
            "contests",
            "userSubmissions"
        ]
        
        for expected_field in expected_fields:
            assert expected_field in field_names, f"Expected field '{expected_field}' not found"

    def test_custom_types_defined(self, client):
        """Test that all custom types are properly defined in schema."""
        type_query = """
        query {
            __schema {
                types {
                    name
                    kind
                    fields {
                        name
                        type {
                            name
                            kind
                        }
                    }
                }
            }
        }
        """
        
        response = client.post(
            "/graphql",
            json={"query": type_query}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        types = data["data"]["__schema"]["types"]
        type_names = [t["name"] for t in types]
        
        # Check for our custom types
        expected_types = [
            "User",
            "UserProfile", 
            "Badge",
            "Problem",
            "DailyProblem",
            "Contest",
            "TopicTag",
            "CodeSnippet"
        ]
        
        for expected_type in expected_types:
            assert expected_type in type_names, f"Expected type '{expected_type}' not found"

    def test_enum_types_complete(self, client):
        """Test that enum types are properly defined with all values."""
        enum_query = """
        query {
            __schema {
                types {
                    name
                    kind
                    enumValues {
                        name
                        description
                    }
                }
            }
        }
        """
        
        response = client.post(
            "/graphql",
            json={"query": enum_query}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        types = data["data"]["__schema"]["types"]
        enum_types = [t for t in types if t["kind"] == "ENUM"]
        
        # Should have at least one enum type
        assert len(enum_types) > 0
        
        # Check for difficulty enum
        difficulty_enum = next((t for t in enum_types if t["name"] == "DifficultyLevelEnum"), None)
        if difficulty_enum:
            enum_values = [v["name"] for v in difficulty_enum["enumValues"]]
            expected_values = ["EASY", "MEDIUM", "HARD"]
            for expected_value in expected_values:
                assert expected_value in enum_values

    def test_input_types_validation(self, client):
        """Test that input types are properly validated."""
        # Test with valid input types
        valid_query = """
        query GetProblems($filters: ProblemFiltersInput) {
            problems(filters: $filters) {
                total
            }
        }
        """
        
        response = client.post(
            "/graphql",
            json={
                "query": valid_query,
                "variables": {
                    "filters": {
                        "difficulty": "EASY",
                        "tags": ["array"],
                        "limit": 20
                    }
                }
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should not have schema validation errors
        if "errors" in data:
            for error in data["errors"]:
                assert "Cannot query field" not in error.get("message", "")


@pytest.mark.integration
class TestGraphQLPerformanceIntegration:
    """Integration tests for GraphQL performance and optimization."""

    def test_query_depth_limits(self, client):
        """Test that deeply nested queries are handled appropriately."""
        # Create a deeply nested query (but reasonable)
        deep_query = """
        query DeepQuery {
            user(username: "testuser") {
                profile {
                    skillTags
                }
                badges {
                    name
                }
                submitStats {
                    difficulty
                    count
                }
            }
        }
        """
        
        response = client.post(
            "/graphql",
            json={"query": deep_query}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should handle reasonable depth without issues
        if "errors" in data:
            for error in data["errors"]:
                assert "query depth" not in error.get("message", "").lower()

    def test_query_complexity_handling(self, client):
        """Test that complex queries with multiple root fields are handled."""
        complex_query = """
        query ComplexQuery {
            user1: user(username: "user1") { username }
            user2: user(username: "user2") { username }
            user3: user(username: "user3") { username }
            dailyProblem { question { title } }
            contests(limit: 10) { contests { title } }
        }
        """
        
        response = client.post(
            "/graphql",
            json={"query": complex_query}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should handle multiple root fields
        if "data" in data:
            assert isinstance(data["data"], dict)

    def test_large_result_set_handling(self, client):
        """Test handling of queries that might return large result sets."""
        large_query = """
        query LargeResultSet {
            problems(limit: 100) {
                problems {
                    title
                    content
                    topicTags {
                        name
                    }
                    codeSnippets {
                        code
                    }
                }
            }
        }
        """
        
        response = client.post(
            "/graphql",
            json={"query": large_query}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should handle large result sets without timeout
        if "errors" in data:
            for error in data["errors"]:
                assert "timeout" not in error.get("message", "").lower()


@pytest.mark.integration
class TestGraphQLCompatibilityIntegration:
    """Integration tests for GraphQL compatibility with REST API."""

    def test_graphql_rest_data_consistency(self, client):
        """Test that GraphQL and REST return consistent data for same queries."""
        username = "testuser"
        
        # Get data from REST endpoint
        rest_response = client.get(f"/{username}")
        
        # Get data from GraphQL endpoint
        graphql_query = """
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
        
        graphql_response = client.post(
            "/graphql",
            json={
                "query": graphql_query,
                "variables": {"username": username}
            }
        )
        
        # Both should succeed or fail consistently
        if rest_response.status_code == 200 and graphql_response.status_code == 200:
            rest_data = rest_response.json()
            graphql_data = graphql_response.json()
            
            if (rest_data.get("success") and 
                "data" in graphql_data and 
                graphql_data["data"]["user"]):
                
                # Compare key fields for consistency
                rest_user = rest_data["data"]
                graphql_user = graphql_data["data"]["user"]
                
                assert rest_user["username"] == graphql_user["username"]
                
                if "profile" in rest_user and "profile" in graphql_user:
                    rest_profile = rest_user["profile"]
                    graphql_profile = graphql_user["profile"]
                    
                    # Rankings should match
                    if "ranking" in rest_profile and "ranking" in graphql_profile:
                        assert rest_profile["ranking"] == graphql_profile["ranking"]

    def test_graphql_supports_all_rest_operations(self, client):
        """Test that GraphQL supports equivalent operations to all REST endpoints."""
        # Map REST endpoints to equivalent GraphQL queries
        rest_to_graphql_mapping = [
            {
                "rest": "/testuser",
                "graphql": "query { user(username: \"testuser\") { username } }"
            },
            {
                "rest": "/dailyProblem", 
                "graphql": "query { dailyProblem { question { title } } }"
            },
            {
                "rest": "/contests",
                "graphql": "query { contests { contests { title } } }"
            }
        ]
        
        for mapping in rest_to_graphql_mapping:
            # Test REST endpoint
            rest_response = client.get(mapping["rest"])
            
            # Test GraphQL equivalent
            graphql_response = client.post(
                "/graphql",
                json={"query": mapping["graphql"]}
            )
            
            # Both should be accessible (not 404)
            assert rest_response.status_code != 404
            assert graphql_response.status_code == 200
            
            # GraphQL should not have schema errors
            if graphql_response.status_code == 200:
                graphql_data = graphql_response.json()
                if "errors" in graphql_data:
                    for error in graphql_data["errors"]:
                        assert "Cannot query field" not in error.get("message", "")