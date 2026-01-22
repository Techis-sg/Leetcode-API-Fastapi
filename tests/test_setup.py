"""
Basic setup tests to verify the project infrastructure is working correctly.
"""

import pytest
from fastapi.testclient import TestClient

from app.core.settings import settings
from app.main import app


def test_settings_loaded():
    """Test that settings are loaded correctly."""
    assert settings.API_TITLE == "LeetCode API"
    assert settings.API_VERSION == "2.0.0"
    assert isinstance(settings.ENABLE_CACHING, bool)
    assert isinstance(settings.RATE_LIMIT_REQUESTS, int)


def test_app_creation():
    """Test that FastAPI app is created successfully."""
    assert app is not None
    assert app.title == settings.API_TITLE
    assert app.version == settings.API_VERSION


def test_health_endpoints():
    """Test basic health check endpoints."""
    client = TestClient(app)

    # Test root endpoint
    response = client.get("/")
    assert response.status_code == 200
    response_data = response.json()
    assert response_data["success"] is True
    assert response_data["message"] == "API is running successfully"
    assert response_data["data"]["message"] == "LeetCode FastAPI is running"
    assert response_data["data"]["version"] == settings.API_VERSION

    # Test health endpoint
    response = client.get("/health")
    assert response.status_code == 200
    response_data = response.json()
    assert response_data["success"] is True
    assert response_data["data"]["status"] == "healthy"
    assert response_data["data"]["service"] == "leetcode-fastapi"


def test_cors_middleware():
    """Test that CORS middleware is configured."""
    client = TestClient(app)

    response = client.options(
        "/",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )

    # Should not return 405 Method Not Allowed due to CORS
    assert response.status_code != 405
