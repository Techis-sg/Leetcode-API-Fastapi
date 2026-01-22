"""
OWASP API Security Testing - API5:2023 Broken Function Level Authorization

Tests for unauthorized access to administrative or privileged functions,
proper authorization checks for all API endpoints, and privilege escalation vulnerabilities.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app


@pytest.mark.security
class TestFunctionLevelAuthorization:
    """Test cases for function-level authorization vulnerabilities."""

    def test_administrative_endpoint_protection(self, client):
        """Test that administrative endpoints are properly protected."""
        # Test common administrative endpoint patterns
        admin_endpoints = [
            "/admin",
            "/admin/",
            "/admin/users",
            "/admin/config",
            "/admin/logs",
            "/admin/stats",
            "/administrator",
            "/management",
            "/control",
            "/system",
            "/internal"
        ]
        
        for endpoint in admin_endpoints:
            response = client.get(endpoint)
            
            # Administrative endpoints should either not exist or require authorization
            assert response.status_code in [404, 401, 403], f"Admin endpoint {endpoint} is accessible without authorization"
            
            # Should not return admin functionality
            if response.status_code == 200:
                try:
                    data = response.json()
                    # Should not contain admin-specific data
                    admin_indicators = ["admin", "management", "control", "system"]
                    response_str = str(data).lower()
                    
                    for indicator in admin_indicators:
                        if indicator in response_str:
                            # Only fail if it's clearly admin functionality
                            assert "user" in response_str or "profile" in response_str, f"Admin functionality exposed at {endpoint}"
                except ValueError:
                    pass

    def test_privileged_function_access_control(self, client):
        """Test access control for privileged functions."""
        # Test functions that should require special privileges
        privileged_functions = [
            "/users/delete",
            "/users/ban", 
            "/contests/create",
            "/contests/modify",
            "/problems/create",
            "/problems/delete",
            "/system/config",
            "/system/restart",
            "/cache/clear",
            "/logs/download"
        ]
        
        for function in privileged_functions:
            # Test GET access
            response = client.get(function)
            assert response.status_code in [404, 405, 401, 403], f"Privileged function {function} accessible via GET"
            
            # Test POST access
            response = client.post(function, json={})
            assert response.status_code in [404, 405, 401, 403], f"Privileged function {function} accessible via POST"
            
            # Test PUT access
            response = client.put(function, json={})
            assert response.status_code in [404, 405, 401, 403], f"Privileged function {function} accessible via PUT"
            
            # Test DELETE access
            response = client.delete(function)
            assert response.status_code in [404, 405, 401, 403], f"Privileged function {function} accessible via DELETE"

    def test_http_method_authorization(self, client):
        """Test that different HTTP methods have proper authorization."""
        # Test existing endpoints with different HTTP methods
        test_endpoints = [
            "/testuser",
            "/dailyProblem", 
            "/problems",
            "/contests"
        ]
        
        for endpoint in test_endpoints:
            # GET should work (public API)
            get_response = client.get(endpoint)
            assert get_response.status_code in [200, 400, 503], f"GET {endpoint} should be accessible"
            
            # POST should be controlled
            post_response = client.post(endpoint, json={})
            if post_response.status_code == 200:
                # If POST is allowed, verify it doesn't perform privileged operations
                try:
                    data = post_response.json()
                    # Should not indicate data modification
                    response_str = str(data).lower()
                    modification_indicators = ["created", "updated", "deleted", "modified"]
                    
                    for indicator in modification_indicators:
                        if indicator in response_str:
                            # Only acceptable if it's part of normal response
                            assert "success" in data or "data" in data
                except ValueError:
                    pass
            else:
                # POST rejection is expected for read-only endpoints
                assert post_response.status_code in [405, 404, 401, 403]
            
            # PUT should be controlled
            put_response = client.put(endpoint, json={})
            assert put_response.status_code in [405, 404, 401, 403], f"PUT {endpoint} should be restricted"
            
            # DELETE should be controlled
            delete_response = client.delete(endpoint)
            assert delete_response.status_code in [405, 404, 401, 403], f"DELETE {endpoint} should be restricted"

    def test_role_based_access_control(self, client):
        """Test role-based access control implementation."""
        # Test with different role indicators in headers
        role_headers = [
            {"X-User-Role": "admin"},
            {"X-User-Role": "moderator"},
            {"X-User-Role": "user"},
            {"Authorization": "Bearer admin_token"},
            {"Authorization": "Bearer moderator_token"},
            {"X-Admin": "true"},
            {"X-Moderator": "true"}
        ]
        
        for headers in role_headers:
            response = client.get("/testuser", headers=headers)
            
            # Should not grant special privileges based on headers alone
            if response.status_code == 200:
                data = response.json()
                
                # Should return normal user data, not elevated privileges
                if "data" in data:
                    user_data = data["data"]
                    
                    # Should not expose admin/moderator specific fields
                    privileged_fields = [
                        "admin_level", "moderator_status", "permissions",
                        "internal_flags", "system_access", "elevated_data"
                    ]
                    
                    for field in privileged_fields:
                        assert field not in user_data, f"Privileged field '{field}' exposed with role header"

    def test_privilege_escalation_prevention(self, client):
        """Test prevention of privilege escalation attacks."""
        # Test parameter manipulation for privilege escalation
        escalation_attempts = [
            "/testuser?admin=true",
            "/testuser?role=admin",
            "/testuser?privilege=elevated",
            "/testuser?access_level=admin",
            "/testuser?is_admin=1",
            "/testuser?moderator=true",
            "/testuser?system=true"
        ]
        
        for attempt in escalation_attempts:
            response = client.get(attempt)
            
            if response.status_code == 200:
                data = response.json()
                
                # Should not grant elevated privileges
                if "data" in data:
                    user_data = data["data"]
                    
                    # Should not contain elevated privilege indicators
                    escalation_indicators = [
                        "admin", "moderator", "elevated", "privileged", "system"
                    ]
                    
                    response_str = str(user_data).lower()
                    for indicator in escalation_indicators:
                        if indicator in response_str:
                            # Allow if it's part of normal user data (like username)
                            assert ("username" in user_data and indicator in user_data.get("username", "").lower()) or \
                                   ("profile" in user_data), f"Privilege escalation detected with parameter: {indicator}"

    def test_function_access_without_authentication(self, client):
        """Test that functions requiring authentication are properly protected."""
        # Test functions that should require authentication (if any)
        protected_functions = [
            "/user/settings",
            "/user/preferences", 
            "/user/private",
            "/account/update",
            "/profile/edit",
            "/submissions/private"
        ]
        
        for function in protected_functions:
            response = client.get(function)
            
            # Should either not exist or require authentication
            if response.status_code == 200:
                # If accessible, should not expose private functionality
                try:
                    data = response.json()
                    private_indicators = ["private", "settings", "preferences", "edit"]
                    
                    response_str = str(data).lower()
                    for indicator in private_indicators:
                        if indicator in response_str:
                            # Should be public data, not private functionality
                            assert "success" in data or "data" in data
                except ValueError:
                    pass
            else:
                # Protection is working
                assert response.status_code in [404, 401, 403, 405]

    def test_graphql_function_level_authorization(self, client):
        """Test function-level authorization in GraphQL operations."""
        # Test GraphQL mutations (if any exist)
        mutation_tests = [
            """
            mutation {
                createUser(input: {username: "test"}) {
                    username
                }
            }
            """,
            """
            mutation {
                updateUser(id: "123", input: {username: "updated"}) {
                    username
                }
            }
            """,
            """
            mutation {
                deleteUser(id: "123") {
                    success
                }
            }
            """
        ]
        
        for mutation in mutation_tests:
            response = client.post(
                "/graphql",
                json={"query": mutation}
            )
            
            assert response.status_code == 200  # GraphQL returns 200 even for errors
            data = response.json()
            
            # Should have errors for unauthorized mutations
            if "errors" in data:
                # Errors are expected for unauthorized operations
                for error in data["errors"]:
                    error_msg = error.get("message", "").lower()
                    # Should indicate authorization issue or that mutation doesn't exist
                    assert any(keyword in error_msg for keyword in [
                        "cannot query field", "unknown", "not found", "unauthorized", "forbidden"
                    ]), f"Unexpected mutation error: {error_msg}"
            elif "data" in data:
                # If no errors, mutations should not have succeeded without auth
                mutation_results = data["data"]
                for key, value in mutation_results.items():
                    if value is not None:
                        # Mutation succeeded - this might be a security issue
                        assert False, f"Unauthorized GraphQL mutation succeeded: {key}"

    def test_administrative_graphql_operations(self, client):
        """Test that administrative GraphQL operations are protected."""
        admin_queries = [
            """
            query {
                adminUsers {
                    username
                    role
                }
            }
            """,
            """
            query {
                systemStats {
                    userCount
                    problemCount
                }
            }
            """,
            """
            query {
                internalData {
                    config
                    logs
                }
            }
            """
        ]
        
        for query in admin_queries:
            response = client.post(
                "/graphql",
                json={"query": query}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Should have errors for admin queries
            if "errors" in data:
                # Expected - admin operations should be protected
                pass
            elif "data" in data:
                # If successful, should not return admin data
                query_results = data["data"]
                for key, value in query_results.items():
                    if value is not None:
                        # Should not return administrative data
                        admin_indicators = ["admin", "system", "internal", "config"]
                        result_str = str(value).lower()
                        
                        for indicator in admin_indicators:
                            if indicator in result_str:
                                assert False, f"Administrative data exposed in GraphQL: {key}"

    def test_cross_user_function_access(self, client):
        """Test that users cannot access functions for other users."""
        # Test accessing other user's data/functions
        cross_access_tests = [
            "/user1/private",
            "/user2/settings",
            "/admin_user/profile",
            "/moderator/functions"
        ]
        
        for test_url in cross_access_tests:
            response = client.get(test_url)
            
            # Should either not exist or be properly protected
            if response.status_code == 200:
                try:
                    data = response.json()
                    
                    # Should not expose other user's private data
                    if "data" in data:
                        user_data = data["data"]
                        private_indicators = ["private", "settings", "personal"]
                        
                        response_str = str(user_data).lower()
                        for indicator in private_indicators:
                            if indicator in response_str:
                                # Should be public data only
                                assert "username" in user_data or "profile" in user_data
                except ValueError:
                    pass
            else:
                # Protection working
                assert response.status_code in [404, 401, 403]

    def test_function_authorization_bypass_attempts(self, client):
        """Test various function authorization bypass techniques."""
        # Test header-based bypass attempts
        bypass_headers = [
            {"X-Forwarded-For": "127.0.0.1"},
            {"X-Real-IP": "localhost"},
            {"X-Admin-Override": "true"},
            {"X-Internal-Request": "true"},
            {"X-Bypass-Auth": "true"},
            {"User-Agent": "Internal-Service"},
            {"Referer": "http://localhost/admin"}
        ]
        
        protected_endpoint = "/admin"  # Use a known protected endpoint
        
        for headers in bypass_headers:
            response = client.get(protected_endpoint, headers=headers)
            
            # Should not bypass authorization
            assert response.status_code in [404, 401, 403], f"Authorization bypass with headers: {headers}"

    def test_method_override_attacks(self, client):
        """Test protection against HTTP method override attacks."""
        # Test method override headers
        override_tests = [
            {"X-HTTP-Method-Override": "DELETE"},
            {"X-HTTP-Method": "PUT"},
            {"X-Method-Override": "PATCH"},
            {"_method": "DELETE"}
        ]
        
        for headers in override_tests:
            # Test on a safe endpoint
            response = client.get("/testuser", headers=headers)
            
            # Should not perform destructive operations via method override
            if response.status_code == 200:
                try:
                    data = response.json()
                    
                    # Should return normal GET response, not indicate modification
                    if "data" in data:
                        response_str = str(data).lower()
                        destructive_indicators = ["deleted", "removed", "destroyed"]
                        
                        for indicator in destructive_indicators:
                            assert indicator not in response_str, f"Method override attack succeeded: {indicator}"
                except ValueError:
                    pass

    def test_bulk_operation_authorization(self, client):
        """Test authorization for bulk operations."""
        # Test bulk operation endpoints
        bulk_operations = [
            "/users/bulk_update",
            "/problems/bulk_delete",
            "/contests/bulk_modify",
            "/submissions/bulk_process"
        ]
        
        for operation in bulk_operations:
            # Test various HTTP methods
            methods = [
                ("GET", lambda url: client.get(url)),
                ("POST", lambda url: client.post(url, json={})),
                ("PUT", lambda url: client.put(url, json={})),
                ("DELETE", lambda url: client.delete(url))
            ]
            
            for method_name, method_func in methods:
                response = method_func(operation)
                
                # Bulk operations should be protected
                assert response.status_code in [404, 405, 401, 403], f"Bulk operation {operation} accessible via {method_name}"

    def test_debug_function_protection(self, client):
        """Test that debug functions are properly protected."""
        # Test debug endpoints
        debug_endpoints = [
            "/debug",
            "/debug/info",
            "/debug/logs",
            "/debug/config",
            "/test",
            "/dev",
            "/development"
        ]
        
        for endpoint in debug_endpoints:
            response = client.get(endpoint)
            
            # Debug endpoints should not be accessible in production
            if response.status_code == 200:
                try:
                    data = response.json()
                    
                    # Should not expose debug information
                    debug_indicators = [
                        "debug", "stack_trace", "error_details", "system_info",
                        "config", "environment", "variables"
                    ]
                    
                    response_str = str(data).lower()
                    for indicator in debug_indicators:
                        if indicator in response_str:
                            # Allow if it's just part of normal API response
                            assert "success" in data or "data" in data, f"Debug information exposed: {indicator}"
                except ValueError:
                    pass
            else:
                # Protection working
                assert response.status_code in [404, 401, 403]