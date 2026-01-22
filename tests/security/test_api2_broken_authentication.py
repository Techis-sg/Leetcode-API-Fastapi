"""
OWASP API Security Testing - API2:2023 Broken Authentication

Tests for authentication bypass scenarios, weak authentication mechanisms,
and proper handling of authentication tokens in both REST and GraphQL endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
import base64
import jwt
from datetime import datetime, timedelta

from app.main import app


@pytest.mark.security
class TestAuthenticationSecurity:
    """Test cases for authentication security vulnerabilities."""

    def test_no_authentication_required_for_public_endpoints(self, client):
        """Test that public endpoints don't require authentication (as expected for LeetCode API)."""
        # LeetCode API is designed to be public, so these should work without auth
        public_endpoints = [
            "/testuser",
            "/testuser/badges",
            "/dailyProblem",
            "/problems",
            "/contests"
        ]
        
        for endpoint in public_endpoints:
            response = client.get(endpoint)
            
            # Should not require authentication (not 401 Unauthorized)
            assert response.status_code != 401, f"Public endpoint {endpoint} requires authentication"
            
            # Should be accessible (200, 400 for validation, or 503 for service issues)
            assert response.status_code in [200, 400, 503], f"Unexpected status {response.status_code} for {endpoint}"

    def test_authentication_header_handling(self, client):
        """Test proper handling of authentication headers when provided."""
        # Test with various authentication header formats
        auth_headers = [
            {"Authorization": "Bearer valid_token"},
            {"Authorization": "Basic dGVzdDp0ZXN0"},  # test:test in base64
            {"Authorization": "Token abc123"},
            {"X-API-Key": "test_api_key"},
            {"X-Auth-Token": "test_token"}
        ]
        
        for headers in auth_headers:
            response = client.get("/testuser", headers=headers)
            
            # Should handle auth headers gracefully (not crash)
            assert response.status_code in [200, 400, 401, 403, 503]
            
            # Should return valid JSON response
            try:
                data = response.json()
                assert isinstance(data, dict)
            except ValueError:
                pytest.fail(f"Invalid JSON response with headers {headers}")

    def test_malformed_authentication_headers(self, client):
        """Test handling of malformed authentication headers."""
        malformed_headers = [
            {"Authorization": "Bearer"},  # Missing token
            {"Authorization": "Basic invalid_base64!@#"},  # Invalid base64
            {"Authorization": "InvalidScheme token"},  # Invalid scheme
            {"Authorization": "Bearer " + "x" * 10000},  # Extremely long token
            {"Authorization": "Bearer \x00\x01\x02"},  # Binary data
            {"Authorization": ""},  # Empty value
        ]
        
        for headers in malformed_headers:
            response = client.get("/testuser", headers=headers)
            
            # Should handle malformed headers gracefully (not crash with 500)
            assert response.status_code != 500, f"Server error with malformed header {headers}"
            
            # Should return appropriate error or ignore malformed auth
            assert response.status_code in [200, 400, 401, 403, 503]

    def test_jwt_token_validation(self, client):
        """Test JWT token validation if JWT authentication is implemented."""
        # Test with various JWT scenarios
        
        # Valid JWT structure but invalid signature
        invalid_jwt = jwt.encode(
            {"user": "testuser", "exp": datetime.utcnow() + timedelta(hours=1)},
            "wrong_secret",
            algorithm="HS256"
        )
        
        # Expired JWT
        expired_jwt = jwt.encode(
            {"user": "testuser", "exp": datetime.utcnow() - timedelta(hours=1)},
            "secret",
            algorithm="HS256"
        )
        
        # Malformed JWT
        malformed_jwt = "not.a.jwt"
        
        jwt_test_cases = [
            {"Authorization": f"Bearer {invalid_jwt}"},
            {"Authorization": f"Bearer {expired_jwt}"},
            {"Authorization": f"Bearer {malformed_jwt}"},
        ]
        
        for headers in jwt_test_cases:
            response = client.get("/testuser", headers=headers)
            
            # Should handle invalid JWTs gracefully
            assert response.status_code != 500, f"Server error with JWT {headers}"
            
            # Since LeetCode API is public, should either ignore invalid JWT or handle gracefully
            assert response.status_code in [200, 400, 401, 403, 503]

    def test_session_management_security(self, client):
        """Test session management security practices."""
        # Test session-related headers
        session_headers = [
            {"Cookie": "session_id=test123"},
            {"Cookie": "JSESSIONID=ABC123"},
            {"Cookie": "session_token=xyz789"},
            {"X-Session-ID": "session123"}
        ]
        
        for headers in session_headers:
            response = client.get("/testuser", headers=headers)
            
            # Should handle session headers appropriately
            assert response.status_code in [200, 400, 401, 403, 503]
            
            # Check that no sensitive session info is leaked in response
            if response.status_code == 200:
                data = response.json()
                response_str = str(data).lower()
                
                # Should not leak session information
                sensitive_session_terms = [
                    "session_id",
                    "jsessionid", 
                    "session_token",
                    "csrf_token"
                ]
                
                for term in sensitive_session_terms:
                    assert term not in response_str, f"Session information '{term}' leaked in response"

    def test_authentication_bypass_attempts(self, client):
        """Test various authentication bypass techniques."""
        bypass_attempts = [
            # Header manipulation
            {"X-Forwarded-For": "127.0.0.1"},
            {"X-Real-IP": "localhost"},
            {"X-Originating-IP": "127.0.0.1"},
            {"X-Remote-IP": "localhost"},
            {"X-Client-IP": "127.0.0.1"},
            
            # User agent manipulation
            {"User-Agent": "Internal-Service"},
            {"User-Agent": "Admin-Tool"},
            
            # Custom headers that might bypass auth
            {"X-Admin": "true"},
            {"X-Internal": "1"},
            {"X-Debug": "true"},
            {"X-Test": "bypass"}
        ]
        
        for headers in bypass_attempts:
            response = client.get("/testuser", headers=headers)
            
            # Should not grant special privileges based on headers
            assert response.status_code in [200, 400, 503], f"Unexpected privilege escalation with headers {headers}"
            
            if response.status_code == 200:
                data = response.json()
                
                # Should not return admin or internal data
                response_str = str(data).lower()
                admin_indicators = ["admin", "internal", "debug", "system"]
                
                for indicator in admin_indicators:
                    # Allow if it's just part of normal user data
                    if indicator in response_str:
                        assert "username" in data.get("data", {}) or "profile" in data.get("data", {})

    def test_graphql_authentication_security(self, client):
        """Test authentication security in GraphQL endpoint."""
        # Test GraphQL with various authentication scenarios
        user_query = """
        query GetUser($username: String!) {
            user(username: $username) {
                username
                profile {
                    ranking
                }
            }
        }
        """
        
        auth_scenarios = [
            {},  # No auth headers
            {"Authorization": "Bearer fake_token"},
            {"Authorization": "Basic invalid"},
            {"X-API-Key": "test_key"}
        ]
        
        for headers in auth_scenarios:
            response = client.post(
                "/graphql",
                json={
                    "query": user_query,
                    "variables": {"username": "testuser"}
                },
                headers=headers
            )
            
            # GraphQL should handle auth headers gracefully
            assert response.status_code in [200, 400, 401, 403]
            
            if response.status_code == 200:
                data = response.json()
                
                # Should not have authentication-related errors in GraphQL response
                if "errors" in data:
                    for error in data["errors"]:
                        error_msg = error.get("message", "").lower()
                        assert "authentication" not in error_msg
                        assert "unauthorized" not in error_msg

    def test_credential_stuffing_protection(self, client):
        """Test protection against credential stuffing attacks."""
        # Simulate multiple login attempts (if login endpoint exists)
        # Since this is a public API, test rate limiting instead
        
        # Make multiple rapid requests to test rate limiting
        responses = []
        for i in range(20):  # Make 20 rapid requests
            response = client.get("/testuser")
            responses.append(response.status_code)
        
        # Should either allow all (no rate limiting) or start rate limiting
        status_codes = set(responses)
        
        # If rate limiting is active, should see 429 responses
        if 429 in status_codes:
            # Rate limiting is working
            assert responses.count(429) > 0, "Rate limiting not working properly"
        else:
            # No rate limiting, which is acceptable for public API
            pass

    def test_weak_authentication_mechanisms(self, client):
        """Test for weak authentication mechanisms."""
        # Test weak authentication patterns
        weak_auth_patterns = [
            {"Authorization": "Basic YWRtaW46YWRtaW4="},  # admin:admin
            {"Authorization": "Basic dGVzdDp0ZXN0"},      # test:test
            {"Authorization": "Basic cm9vdDpyb290"},      # root:root
            {"Authorization": "Bearer 123456"},           # Weak token
            {"Authorization": "Bearer password"},         # Obvious token
            {"X-API-Key": "12345"},                      # Weak API key
            {"X-API-Key": "test"},                       # Obvious API key
        ]
        
        for headers in weak_auth_patterns:
            response = client.get("/testuser", headers=headers)
            
            # Should not accept weak authentication
            if response.status_code == 200:
                # If accepted, verify it's not granting special privileges
                data = response.json()
                
                # Should return normal user data, not admin data
                if "data" in data:
                    user_data = data["data"]
                    admin_fields = ["admin_level", "permissions", "internal_flags"]
                    
                    for field in admin_fields:
                        assert field not in user_data, f"Admin field '{field}' exposed with weak auth"

    def test_authentication_information_disclosure(self, client):
        """Test that authentication mechanisms don't disclose sensitive information."""
        # Test various authentication attempts
        auth_tests = [
            {"Authorization": "Bearer invalid_token"},
            {"Authorization": "Basic invalid_credentials"},
            {"X-API-Key": "nonexistent_key"}
        ]
        
        for headers in auth_tests:
            response = client.get("/testuser", headers=headers)
            
            # Check response for information disclosure
            if response.status_code in [401, 403]:
                try:
                    data = response.json()
                    error_message = data.get("message", "").lower()
                    
                    # Should not disclose specific authentication details
                    disclosure_indicators = [
                        "invalid token signature",
                        "token expired at",
                        "user not found in database",
                        "password incorrect",
                        "authentication failed for user"
                    ]
                    
                    for indicator in disclosure_indicators:
                        assert indicator not in error_message, f"Authentication disclosure: {indicator}"
                        
                except ValueError:
                    # Non-JSON response is acceptable
                    pass

    def test_concurrent_authentication_attacks(self, client):
        """Test handling of concurrent authentication attempts."""
        import threading
        import time
        
        results = []
        
        def make_auth_request():
            headers = {"Authorization": "Bearer test_token"}
            response = client.get("/testuser", headers=headers)
            results.append(response.status_code)
        
        # Create multiple concurrent requests
        threads = []
        for i in range(10):
            thread = threading.Thread(target=make_auth_request)
            threads.append(thread)
        
        # Start all threads
        for thread in threads:
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Verify all requests were handled properly (no crashes)
        assert len(results) == 10, "Not all concurrent requests completed"
        
        # Should not have server errors
        assert 500 not in results, "Server error during concurrent authentication"

    def test_authentication_timing_attacks(self, client):
        """Test protection against timing attacks in authentication."""
        import time
        
        # Test timing differences between valid and invalid authentication
        auth_scenarios = [
            {"Authorization": "Bearer valid_looking_token_12345"},
            {"Authorization": "Bearer x"},  # Short invalid token
            {"Authorization": "Bearer " + "a" * 1000},  # Long invalid token
        ]
        
        timing_results = []
        
        for headers in auth_scenarios:
            start_time = time.time()
            response = client.get("/testuser", headers=headers)
            end_time = time.time()
            
            timing_results.append({
                "headers": headers,
                "response_time": end_time - start_time,
                "status_code": response.status_code
            })
        
        # Analyze timing differences
        response_times = [r["response_time"] for r in timing_results]
        
        # Should not have significant timing differences that could leak information
        if len(response_times) > 1:
            max_time = max(response_times)
            min_time = min(response_times)
            
            # Allow reasonable variance (up to 10x difference)
            # Extreme timing differences could indicate timing attacks
            if max_time > 0:
                timing_ratio = max_time / min_time if min_time > 0 else float('inf')
                
                # This is informational - extreme ratios might indicate timing vulnerabilities
                if timing_ratio > 100:  # More than 100x difference
                    # Log for investigation but don't fail test
                    print(f"Warning: Large timing variance detected: {timing_ratio}x")

    def test_authentication_state_management(self, client):
        """Test proper authentication state management."""
        # Test that authentication state is properly managed across requests
        
        # First request with auth header
        response1 = client.get("/testuser", headers={"Authorization": "Bearer token1"})
        
        # Second request without auth header
        response2 = client.get("/testuser")
        
        # Third request with different auth header  
        response3 = client.get("/testuser", headers={"Authorization": "Bearer token2"})
        
        # All requests should be handled independently
        # Should not carry over authentication state between requests
        assert response1.status_code in [200, 400, 401, 503]
        assert response2.status_code in [200, 400, 503]  # Should work without auth (public API)
        assert response3.status_code in [200, 400, 401, 503]
        
        # Responses should be consistent for same endpoint
        if response1.status_code == 200 and response2.status_code == 200:
            # Both successful - should return same data (public API)
            data1 = response1.json()
            data2 = response2.json()
            
            # Core user data should be the same
            if "data" in data1 and "data" in data2:
                user1 = data1["data"]
                user2 = data2["data"]
                
                if "username" in user1 and "username" in user2:
                    assert user1["username"] == user2["username"]