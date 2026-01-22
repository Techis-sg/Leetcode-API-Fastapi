"""
OWASP API Security Testing - API8:2023 Security Misconfiguration

Tests for insecure default configurations, exposed debug information,
proper CORS configuration, security headers, and information disclosure
in error messages and responses.
"""

import pytest
from fastapi.testclient import TestClient
import json

from app.main import app


@pytest.mark.security
class TestSecurityMisconfiguration:
    """Test cases for security misconfiguration vulnerabilities."""

    def test_security_headers_presence(self, client):
        """Test that proper security headers are present in responses."""
        response = client.get("/testuser")
        
        # Check for important security headers
        security_headers = {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": ["DENY", "SAMEORIGIN"],
            "X-XSS-Protection": "1; mode=block",
            "Strict-Transport-Security": "max-age=",  # Should contain max-age
            "Content-Security-Policy": None,  # Should be present
            "Referrer-Policy": None  # Should be present
        }
        
        headers = response.headers
        
        for header_name, expected_value in security_headers.items():
            if header_name in headers:
                header_value = headers[header_name]
                
                if isinstance(expected_value, list):
                    # Check if header value is one of the expected values
                    assert any(exp_val in header_value for exp_val in expected_value), f"Invalid {header_name}: {header_value}"
                elif isinstance(expected_value, str):
                    # Check if header contains expected string
                    assert expected_value in header_value, f"Invalid {header_name}: {header_value}"
                # If expected_value is None, just check presence (already verified by being in this block)
            else:
                # Some security headers are optional but recommended
                if header_name in ["X-Content-Type-Options", "X-Frame-Options"]:
                    print(f"Warning: Missing recommended security header: {header_name}")

    def test_cors_configuration(self, client):
        """Test CORS configuration for security issues."""
        # Test CORS with various origins
        cors_test_origins = [
            "http://malicious.com",
            "https://attacker.evil",
            "null",
            "*",
            "http://localhost:3000"  # Common dev origin
        ]
        
        for origin in cors_test_origins:
            response = client.options(
                "/testuser",
                headers={"Origin": origin}
            )
            
            # Check CORS headers in response
            cors_headers = {
                "Access-Control-Allow-Origin": response.headers.get("Access-Control-Allow-Origin"),
                "Access-Control-Allow-Credentials": response.headers.get("Access-Control-Allow-Credentials"),
                "Access-Control-Allow-Methods": response.headers.get("Access-Control-Allow-Methods"),
                "Access-Control-Allow-Headers": response.headers.get("Access-Control-Allow-Headers")
            }
            
            # Verify CORS is not overly permissive
            if cors_headers["Access-Control-Allow-Origin"]:
                allow_origin = cors_headers["Access-Control-Allow-Origin"]
                
                # Should not allow all origins with credentials
                if allow_origin == "*":
                    credentials_allowed = cors_headers.get("Access-Control-Allow-Credentials", "").lower()
                    assert credentials_allowed != "true", "Dangerous CORS: wildcard origin with credentials"
                
                # Should not reflect arbitrary origins
                if origin in ["http://malicious.com", "https://attacker.evil"]:
                    assert allow_origin != origin, f"CORS reflects malicious origin: {origin}"

    def test_debug_information_exposure(self, client):
        """Test that debug information is not exposed in production."""
        # Test various endpoints for debug information
        test_endpoints = [
            "/testuser",
            "/dailyProblem",
            "/problems",
            "/contests"
        ]
        
        debug_indicators = [
            "traceback", "stack trace", "debug", "development",
            "exception", "error details", "internal error",
            "file path", "line number", "function name",
            "sql query", "database error", "connection string"
        ]
        
        for endpoint in test_endpoints:
            response = client.get(endpoint)
            
            if response.status_code >= 400:
                # Check error responses for debug information
                try:
                    data = response.json()
                    response_str = str(data).lower()
                    
                    for indicator in debug_indicators:
                        assert indicator not in response_str, f"Debug information exposed in {endpoint}: {indicator}"
                        
                except ValueError:
                    # Check raw text response
                    content = response.text.lower()
                    for indicator in debug_indicators:
                        assert indicator not in content, f"Debug information in raw response {endpoint}: {indicator}"

    def test_server_information_disclosure(self, client):
        """Test that server information is not unnecessarily disclosed."""
        response = client.get("/testuser")
        
        # Check response headers for server information
        sensitive_headers = [
            "Server", "X-Powered-By", "X-AspNet-Version",
            "X-AspNetMvc-Version", "X-Runtime", "X-Version"
        ]
        
        for header in sensitive_headers:
            if header in response.headers:
                header_value = response.headers[header].lower()
                
                # Should not expose detailed version information
                version_indicators = [
                    "apache/", "nginx/", "iis/", "python/", "fastapi/",
                    "uvicorn/", "gunicorn/", "version", "v1.", "v2."
                ]
                
                for indicator in version_indicators:
                    if indicator in header_value:
                        # Allow generic server names but not detailed versions
                        detailed_version_patterns = [
                            r"\d+\.\d+\.\d+",  # x.y.z version pattern
                            "beta", "alpha", "rc", "dev"
                        ]
                        
                        import re
                        for pattern in detailed_version_patterns:
                            if re.search(pattern, header_value):
                                print(f"Warning: Detailed server version exposed: {header}={header_value}")

    def test_error_message_information_disclosure(self, client):
        """Test that error messages don't disclose sensitive information."""
        # Test various error conditions
        error_inducing_requests = [
            "/nonexistent_endpoint",
            "/testuser/invalid_subpath",
            "/problems?invalid_param=value",
            "/contests?limit=invalid",
            "/../../../etc/passwd",  # Path traversal attempt
            "/testuser?param=" + "x" * 10000  # Large parameter
        ]
        
        for request in error_inducing_requests:
            response = client.get(request)
            
            if response.status_code >= 400:
                try:
                    data = response.json()
                    error_content = str(data).lower()
                    
                    # Check for sensitive information in error messages
                    sensitive_info = [
                        "database", "sql", "connection", "password",
                        "secret", "key", "token", "internal",
                        "file not found", "directory", "path",
                        "stack trace", "traceback", "exception"
                    ]
                    
                    for info in sensitive_info:
                        if info in error_content:
                            # Allow generic error messages but not detailed internal info
                            generic_allowed = [
                                "not found", "invalid", "error", "bad request"
                            ]
                            
                            is_generic = any(generic in error_content for generic in generic_allowed)
                            if not is_generic:
                                assert False, f"Sensitive information in error: {info} for {request}"
                                
                except ValueError:
                    # Check raw error response
                    content = response.text.lower()
                    if "internal server error" in content or "500" in content:
                        # Should not expose internal error details
                        assert "traceback" not in content
                        assert "exception" not in content

    def test_default_credentials_and_endpoints(self, client):
        """Test for default credentials and insecure default endpoints."""
        # Test common default endpoints
        default_endpoints = [
            "/admin/admin",  # Default admin path
            "/administrator",
            "/manager",
            "/console",
            "/dashboard",
            "/phpmyadmin",
            "/wp-admin",
            "/api/v1/admin"
        ]
        
        for endpoint in default_endpoints:
            response = client.get(endpoint)
            
            # Default endpoints should not be accessible
            if response.status_code == 200:
                try:
                    data = response.json()
                    
                    # Should not provide admin functionality
                    admin_indicators = [
                        "admin", "administrator", "management", "console",
                        "dashboard", "control panel", "login"
                    ]
                    
                    response_str = str(data).lower()
                    for indicator in admin_indicators:
                        if indicator in response_str:
                            # Should be error or redirect, not actual admin interface
                            assert "error" in response_str or "not found" in response_str, f"Default admin endpoint accessible: {endpoint}"
                            
                except ValueError:
                    # Check for HTML admin interfaces
                    content = response.text.lower()
                    html_admin_indicators = [
                        "<title>admin", "<title>login", "admin panel",
                        "administrator", "control panel"
                    ]
                    
                    for indicator in html_admin_indicators:
                        assert indicator not in content, f"HTML admin interface at default endpoint: {endpoint}"
            else:
                # Should return 404 or 403, not 401 (which implies endpoint exists)
                assert response.status_code in [404, 403], f"Default endpoint {endpoint} returns {response.status_code}"

    def test_http_methods_configuration(self, client):
        """Test HTTP methods configuration for security issues."""
        # Test various HTTP methods on endpoints
        test_endpoint = "/testuser"
        
        http_methods = [
            ("GET", client.get),
            ("POST", lambda url: client.post(url, json={})),
            ("PUT", lambda url: client.put(url, json={})),
            ("DELETE", client.delete),
            ("PATCH", lambda url: client.patch(url, json={})),
            ("HEAD", client.head),
            ("OPTIONS", client.options),
            ("TRACE", lambda url: client.request("TRACE", url)),
            ("CONNECT", lambda url: client.request("CONNECT", url))
        ]
        
        for method_name, method_func in http_methods:
            try:
                response = method_func(test_endpoint)
                
                # Dangerous methods should not be allowed
                if method_name in ["TRACE", "CONNECT"]:
                    assert response.status_code in [405, 501], f"Dangerous HTTP method {method_name} allowed"
                
                # Check for method-specific security issues
                if method_name == "OPTIONS" and response.status_code == 200:
                    # OPTIONS should not expose sensitive methods
                    allow_header = response.headers.get("Allow", "")
                    dangerous_methods = ["TRACE", "CONNECT", "DELETE"]
                    
                    for dangerous in dangerous_methods:
                        if dangerous in allow_header:
                            print(f"Warning: Dangerous method {dangerous} advertised in OPTIONS")
                
            except Exception as e:
                # Some methods might not be implemented
                pass

    def test_file_upload_configuration(self, client):
        """Test file upload configuration for security issues."""
        # Test file upload endpoints (if they exist)
        upload_endpoints = [
            "/upload",
            "/file/upload", 
            "/avatar/upload",
            "/import"
        ]
        
        # Test with various file types
        test_files = [
            ("test.txt", "text content", "text/plain"),
            ("test.html", "<html><body>test</body></html>", "text/html"),
            ("test.js", "alert('xss')", "application/javascript"),
            ("test.php", "<?php echo 'test'; ?>", "application/x-php"),
            ("test.exe", b"\x4d\x5a", "application/octet-stream")  # PE header
        ]
        
        for endpoint in upload_endpoints:
            for filename, content, content_type in test_files:
                files = {"file": (filename, content, content_type)}
                response = client.post(endpoint, files=files)
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                        
                        # Should validate file types
                        if data.get("success") is True:
                            # Executable files should not be accepted
                            if filename.endswith(('.exe', '.php', '.js')):
                                assert False, f"Dangerous file type accepted: {filename} at {endpoint}"
                            
                    except ValueError:
                        pass
                elif response.status_code not in [404, 405]:
                    # Should have proper validation errors
                    assert response.status_code in [400, 413, 415, 422], f"Unexpected upload response: {response.status_code}"

    def test_api_documentation_exposure(self, client):
        """Test that API documentation doesn't expose sensitive information."""
        # Test API documentation endpoints
        doc_endpoints = [
            "/docs",
            "/redoc",
            "/openapi.json",
            "/swagger.json",
            "/api-docs",
            "/documentation"
        ]
        
        for endpoint in doc_endpoints:
            response = client.get(endpoint)
            
            if response.status_code == 200:
                try:
                    if endpoint.endswith('.json'):
                        # Check OpenAPI/Swagger JSON
                        data = response.json()
                        
                        # Should not expose internal endpoints
                        paths = data.get("paths", {})
                        for path in paths.keys():
                            internal_indicators = [
                                "/admin", "/internal", "/debug", "/test",
                                "/dev", "/private", "/secret"
                            ]
                            
                            for indicator in internal_indicators:
                                assert indicator not in path, f"Internal endpoint exposed in API docs: {path}"
                        
                        # Should not expose sensitive parameters
                        for path_info in paths.values():
                            for method_info in path_info.values():
                                if isinstance(method_info, dict):
                                    parameters = method_info.get("parameters", [])
                                    for param in parameters:
                                        if isinstance(param, dict):
                                            param_name = param.get("name", "").lower()
                                            sensitive_params = [
                                                "password", "secret", "key", "token",
                                                "admin", "internal", "debug"
                                            ]
                                            
                                            for sensitive in sensitive_params:
                                                assert sensitive not in param_name, f"Sensitive parameter in docs: {param_name}"
                    else:
                        # Check HTML documentation
                        content = response.text.lower()
                        
                        # Should not expose sensitive endpoints in HTML docs
                        sensitive_endpoints = [
                            "/admin", "/internal", "/debug", "/secret"
                        ]
                        
                        for endpoint_name in sensitive_endpoints:
                            assert endpoint_name not in content, f"Sensitive endpoint in HTML docs: {endpoint_name}"
                            
                except (ValueError, json.JSONDecodeError):
                    pass

    def test_environment_information_disclosure(self, client):
        """Test that environment information is not disclosed."""
        # Test endpoints that might expose environment info
        info_endpoints = [
            "/info",
            "/status", 
            "/health",
            "/version",
            "/env",
            "/config"
        ]
        
        for endpoint in info_endpoints:
            response = client.get(endpoint)
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    response_str = str(data).lower()
                    
                    # Should not expose sensitive environment information
                    sensitive_env_info = [
                        "database_url", "secret_key", "api_key",
                        "password", "connection_string", "private_key",
                        "aws_access_key", "aws_secret", "token",
                        "development", "debug=true", "test_mode"
                    ]
                    
                    for info in sensitive_env_info:
                        assert info not in response_str, f"Sensitive environment info exposed: {info} at {endpoint}"
                    
                    # Version info should be generic
                    if "version" in response_str:
                        # Should not expose detailed internal versions
                        detailed_version_indicators = [
                            "internal", "build", "commit", "hash", "dev", "alpha", "beta"
                        ]
                        
                        for indicator in detailed_version_indicators:
                            if indicator in response_str:
                                print(f"Warning: Detailed version info at {endpoint}: {indicator}")
                                
                except ValueError:
                    pass

    def test_cache_configuration(self, client):
        """Test cache configuration for security issues."""
        response = client.get("/testuser")
        
        # Check cache-related headers
        cache_headers = {
            "Cache-Control": response.headers.get("Cache-Control"),
            "Pragma": response.headers.get("Pragma"),
            "Expires": response.headers.get("Expires"),
            "ETag": response.headers.get("ETag")
        }
        
        # Verify appropriate cache settings
        cache_control = cache_headers.get("Cache-Control", "").lower()
        
        # For API responses, should have appropriate cache settings
        if cache_control:
            # Should not cache sensitive data indefinitely
            if "max-age" in cache_control:
                # Extract max-age value
                import re
                max_age_match = re.search(r'max-age=(\d+)', cache_control)
                if max_age_match:
                    max_age = int(max_age_match.group(1))
                    # Should not cache for extremely long periods (> 1 day)
                    assert max_age <= 86400, f"Excessive cache duration: {max_age} seconds"
            
            # Should include appropriate cache directives for sensitive data
            if any(sensitive in response.request.url.path for sensitive in ["/user", "/profile", "/submission"]):
                # Sensitive endpoints should have cache controls
                sensitive_cache_directives = ["private", "no-cache", "no-store"]
                has_sensitive_directive = any(directive in cache_control for directive in sensitive_cache_directives)
                
                if not has_sensitive_directive and "public" in cache_control:
                    print(f"Warning: Sensitive endpoint may be publicly cached: {response.request.url.path}")

    def test_content_type_configuration(self, client):
        """Test content type configuration for security issues."""
        response = client.get("/testuser")
        
        # Check content type headers
        content_type = response.headers.get("Content-Type", "").lower()
        
        # Should have proper content type
        if response.status_code == 200:
            assert "application/json" in content_type, f"Unexpected content type: {content_type}"
            
            # Should include charset
            if "charset" not in content_type:
                print("Warning: Missing charset in Content-Type header")
        
        # Test with Accept header manipulation
        accept_headers = [
            "text/html",
            "application/xml", 
            "text/plain",
            "*/*"
        ]
        
        for accept in accept_headers:
            response = client.get("/testuser", headers={"Accept": accept})
            
            if response.status_code == 200:
                response_content_type = response.headers.get("Content-Type", "").lower()
                
                # Should not change response format based on Accept header for API endpoints
                # (This prevents some types of attacks)
                assert "application/json" in response_content_type, f"Content type changed based on Accept header: {response_content_type}"