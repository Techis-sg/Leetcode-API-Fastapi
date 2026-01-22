"""
Integration tests for GraphQL endpoint.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_graphql_endpoint_exists():
    """Test that GraphQL endpoint is accessible."""
    # Test GraphQL introspection query
    introspection_query = """
    query IntrospectionQuery {
        __schema {
            queryType {
                name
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
    assert data["data"]["__schema"]["queryType"]["name"] == "Query"


def test_graphql_playground_accessible():
    """Test that GraphQL endpoint is accessible via GET."""
    response = client.get("/graphql")
    
    assert response.status_code == 200
    # Strawberry returns JSON schema information on GET requests
    assert "application/json" in response.headers.get("content-type", "")


def test_graphql_schema_has_expected_fields():
    """Test that GraphQL schema contains expected query fields."""
    schema_query = """
    query {
        __schema {
            queryType {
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
        json={"query": schema_query}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    fields = data["data"]["__schema"]["queryType"]["fields"]
    field_names = [field["name"] for field in fields]
    
    # Check that key fields are present
    expected_fields = [
        "user",
        "dailyProblem",
        "problem",
        "problems",
        "contests",
        "userSubmissions"
    ]
    
    for expected_field in expected_fields:
        assert expected_field in field_names, f"Expected field '{expected_field}' not found in schema"


def test_graphql_error_handling():
    """Test GraphQL error handling for invalid queries."""
    invalid_query = """
    query {
        invalidField {
            nonExistentField
        }
    }
    """
    
    response = client.post(
        "/graphql",
        json={"query": invalid_query}
    )
    
    assert response.status_code == 200  # GraphQL returns 200 even for errors
    data = response.json()
    assert "errors" in data
    assert len(data["errors"]) > 0


def test_graphql_query_validation():
    """Test GraphQL query validation."""
    malformed_query = """
    query {
        user(username: "test"
        # Missing closing brace
    """
    
    response = client.post(
        "/graphql",
        json={"query": malformed_query}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "errors" in data


@pytest.mark.asyncio
async def test_graphql_user_query_structure():
    """Test that user query has correct structure (without actual API calls)."""
    user_query = """
    query {
        user(username: "nonexistent") {
            username
            profile {
                ranking
                reputation
            }
        }
    }
    """
    
    response = client.post(
        "/graphql",
        json={"query": user_query}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Should not have errors in the query structure
    if "errors" in data:
        # Check if errors are related to data fetching, not schema issues
        for error in data["errors"]:
            assert "Cannot query field" not in error.get("message", "")


@pytest.mark.asyncio
async def test_graphql_problem_query_structure():
    """Test that problem queries have correct structure."""
    problem_query = """
    query {
        dailyProblem {
            date
            question {
                title
                difficulty
                likes
                dislikes
            }
        }
    }
    """
    
    response = client.post(
        "/graphql",
        json={"query": problem_query}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Should not have schema-related errors
    if "errors" in data:
        for error in data["errors"]:
            assert "Cannot query field" not in error.get("message", "")


def test_graphql_enum_types():
    """Test that enum types are properly defined in schema."""
    enum_query = """
    query {
        __schema {
            types {
                name
                kind
                enumValues {
                    name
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
    enum_names = [t["name"] for t in enum_types]
    
    # Check for our custom enums (at least one should be present)
    expected_enums = ["DifficultyLevelEnum"]
    
    for expected_enum in expected_enums:
        assert expected_enum in enum_names, f"Expected enum '{expected_enum}' not found"
    
    # Verify that we have some enums defined
    assert len(enum_types) > 0, "No enum types found in schema"