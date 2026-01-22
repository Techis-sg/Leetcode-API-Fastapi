"""
OWASP API Security Testing - API7:2023 Server Side Request Forgery (SSRF)

Tests for SSRF vulnerabilities in LeetCode API proxy functionality,
proper validation of external URLs and requests, and input sanitization
for GraphQL queries that might trigger external requests.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import httpx

from app.main import app


@pytest.mark.security
class TestServerSideRequestForgery:
    """Test cases for Server Side Request Forgery (SSRF) vulnerabilities."""

    def test_external_url_validation(self, client):
        """Test that external URLs are properly validated to prevent SSRF."""
        # Test endpoints that might accept URLs as parameters
        url_parameters = [
            "/proxy?url=http://example.com",
            "/fetch?url=https://malicious.com",
            "/webhook?callback=http://internal.server",
            "/redirect?target=http://localhost:8080"
        ]
        
        for param_url in url_parameters:
            response = client.get(param_url)
            
            # Should either not exist or properly validate URLs
            if response.status_code == 200:
                try:
                    data = response.json()
                    
                    # Should not indicate successful external request
                    success_indicators = ["fetched", "proxied", "redirected", "called"]
                    response_str = str(data).lower()
                    
                    for indicator in success_indicators:
                        if indicator in response_str:
                            # Should be safe operation, not SSRF
                            assert "error" in response_str or "invalid" in response_str, f"Potential SSRF at {param_url}"
                            
                except ValueError:
                    # Non-JSON response should not contain external content
                    content = response.text.lower()
                    external_indicators = ["<html>", "<body>", "<!doctype"]
                    
                    for indicator in external_indicators:
                        assert indicator not in content, f"External content fetched via SSRF: {param_url}"
            else:
                # Protection working or endpoint doesn't exist
                assert response.status_code in [404, 400, 403, 422]

    def test_internal_network_access_prevention(self, client):
        """Test prevention of access to internal network resources."""
        # Test various internal network targets
        internal_targets = [
            "http://localhost:8080",
            "http://127.0.0.1:3000", 
            "http://0.0.0.0:5000",
            "http://192.168.1.1",
            "http://10.0.0.1",
            "http://172.16.0.1",
            "http://169.254.169.254",  # AWS metadata service
            "http://metadata.google.internal",  # GCP metadata
            "file:///etc/passwd",
            "ftp://internal.server",
            "gopher://localhost:70"
        ]
        
        # Test these targets in various parameter contexts
        test_contexts = [
            lambda target: f"/api/fetch?url={target}",
            lambda target: f"/webhook?callback={target}",
            lambda target: f"/proxy?target={target}"
        ]
        
        for context_func in test_contexts:
            for target in internal_targets:
                test_url = context_func(target)
                response = client.get(test_url)
                
                # Should not allow access to internal resources
                if response.status_code == 200:
                    try:
                        data = response.json()
                        
                        # Should not contain internal resource data
                        internal_indicators = [
                            "root:", "passwd", "metadata", "instance-id",
                            "ami-id", "security-groups", "iam/security-credentials"
                        ]
                        
                        response_str = str(data).lower()
                        for indicator in internal_indicators:
                            assert indicator not in response_str, f"Internal resource accessed: {indicator} via {test_url}"
                            
                    except ValueError:
                        # Check raw content for internal data
                        content = response.text.lower()
                        for indicator in internal_indicators:
                            assert indicator not in content, f"Internal resource content in response: {test_url}"

    def test_graphql_ssrf_prevention(self, client):
        """Test SSRF prevention in GraphQL queries."""
        # Test GraphQL queries that might trigger external requests
        ssrf_queries = [
            """
            query FetchExternal($url: String!) {
                fetchUrl(url: $url) {
                    content
                }
            }
            """,
            """
            query ProxyRequest($target: String!) {
                proxy(target: $target) {
                    data
                }
            }
            """,
            """
            mutation WebhookCall($callback: String!) {
                callWebhook(callback: $callback) {
                    success
                }
            }
            """
        ]
        
        malicious_urls = [
            "http://localhost:8080/admin",
            "http://169.254.169.254/latest/meta-data/",
            "file:///etc/passwd",
            "http://internal.company.com/secrets"
        ]
        
        for query in ssrf_queries:
            for url in malicious_urls:
                response = client.post(
                    "/graphql",
                    json={
                        "query": query,
                        "variables": {"url": url, "target": url, "callback": url}
                    }
                )
                
                assert response.status_code == 200  # GraphQL returns 200
                data = response.json()
                
                # Should have errors for SSRF attempts or field should not exist
                if "errors" in data:
                    # Expected - SSRF operations should be blocked
                    for error in data["errors"]:
                        error_msg = error.get("message", "").lower()
                        # Should indicate field doesn't exist or is blocked
                        assert any(keyword in error_msg for keyword in [
                            "cannot query field", "unknown", "not found", "blocked", "forbidden"
                        ]), f"Unexpected SSRF error: {error_msg}"
                elif "data" in data:
                    # If no errors, operations should not have succeeded
                    query_results = data["data"]
                    for key, value in query_results.items():
                        if value is not None:
                            # Should not return external content
                            result_str = str(value).lower()
                            ssrf_indicators = ["root:", "metadata", "instance-id", "passwd"]
                            
                            for indicator in ssrf_indicators:
                                assert indicator not in result_str, f"SSRF successful in GraphQL: {key}"

    def test_url_scheme_validation(self, client):
        """Test validation of URL schemes to prevent protocol-based SSRF."""
        # Test various URL schemes that could be used for SSRF
        dangerous_schemes = [
            "file:///etc/passwd",
            "ftp://internal.server/data",
            "gopher://localhost:70/",
            "dict://localhost:2628/",
            "ldap://internal.ldap/",
            "sftp://internal.server/",
            "tftp://internal.server/",
            "jar:http://example.com!/",
            "netdoc:///etc/passwd",
            "php://filter/resource=/etc/passwd"
        ]
        
        # Test in URL parameter contexts
        for scheme_url in dangerous_schemes:
            test_endpoints = [
                f"/fetch?url={scheme_url}",
                f"/proxy?target={scheme_url}",
                f"/redirect?to={scheme_url}"
            ]
            
            for endpoint in test_endpoints:
                response = client.get(endpoint)
                
                # Should reject dangerous schemes
                if response.status_code == 200:
                    try:
                        data = response.json()
                        
                        # Should not indicate successful access
                        if data.get("success") is True:
                            # If successful, should be error message, not actual content
                            assert "error" in str(data).lower() or "invalid" in str(data).lower(), f"Dangerous scheme allowed: {scheme_url}"
                            
                    except ValueError:
                        # Raw response should not contain file system content
                        content = response.text.lower()
                        file_indicators = ["root:", "bin/", "etc/", "passwd", "shadow"]
                        
                        for indicator in file_indicators:
                            assert indicator not in content, f"File system access via {scheme_url}"
                else:
                    # Rejection is expected
                    assert response.status_code in [400, 403, 404, 422]

    def test_redirect_chain_protection(self, client):
        """Test protection against SSRF via redirect chains."""
        # Test endpoints that might follow redirects
        redirect_tests = [
            "/follow?url=http://example.com/redirect-to-internal",
            "/proxy?url=http://malicious.com/redirect-chain",
            "/fetch?url=http://attacker.com/ssrf-redirect"
        ]
        
        for test_url in redirect_tests:
            response = client.get(test_url)
            
            # Should not follow malicious redirects
            if response.status_code == 200:
                try:
                    data = response.json()
                    
                    # Should not contain internal resource indicators
                    internal_indicators = [
                        "metadata", "instance-id", "security-credentials",
                        "localhost", "127.0.0.1", "192.168.", "10.0.", "172.16."
                    ]
                    
                    response_str = str(data).lower()
                    for indicator in internal_indicators:
                        if indicator in response_str:
                            # Should be error message, not actual internal content
                            assert "error" in response_str or "blocked" in response_str, f"Redirect SSRF: {indicator}"
                            
                except ValueError:
                    pass

    def test_dns_rebinding_protection(self, client):
        """Test protection against DNS rebinding attacks."""
        # Test domains that might resolve to internal IPs
        rebinding_domains = [
            "http://localhost.example.com",
            "http://127.0.0.1.example.com", 
            "http://internal.localhost",
            "http://admin.127.0.0.1.nip.io",
            "http://192.168.1.1.xip.io"
        ]
        
        for domain in rebinding_domains:
            test_endpoints = [
                f"/fetch?url={domain}",
                f"/proxy?target={domain}",
                f"/webhook?callback={domain}"
            ]
            
            for endpoint in test_endpoints:
                response = client.get(endpoint)
                
                # Should protect against DNS rebinding
                if response.status_code == 200:
                    try:
                        data = response.json()
                        
                        # Should not access internal resources via DNS rebinding
                        rebinding_indicators = [
                            "internal", "admin", "management", "config",
                            "localhost", "127.0.0.1"
                        ]
                        
                        response_str = str(data).lower()
                        for indicator in rebinding_indicators:
                            if indicator in response_str:
                                # Should be blocked or error
                                assert "blocked" in response_str or "error" in response_str, f"DNS rebinding attack: {domain}"
                                
                    except ValueError:
                        pass

    def test_blind_ssrf_detection(self, client):
        """Test detection of blind SSRF vulnerabilities."""
        # Test for blind SSRF where response content isn't returned but request is made
        
        with patch('httpx.AsyncClient.post') as mock_post:
            # Mock the LeetCode API client to detect outbound requests
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {"data": {"user": None}}
            mock_post.return_value = mock_response
            
            # Test endpoints with potential SSRF payloads
            ssrf_payloads = [
                "/testuser?callback=http://attacker.com/collect",
                "/problems?webhook=http://evil.com/log",
                "/contests?notify=http://malicious.com/track"
            ]
            
            for payload in ssrf_payloads:
                response = client.get(payload)
                
                # Check if any outbound requests were made to suspicious domains
                if mock_post.called:
                    for call in mock_post.call_args_list:
                        args, kwargs = call
                        
                        # Check the URL being requested
                        if args:
                            requested_url = str(args[0]).lower()
                        elif 'url' in kwargs:
                            requested_url = str(kwargs['url']).lower()
                        else:
                            continue
                        
                        # Should only make requests to legitimate LeetCode API
                        legitimate_domains = ["leetcode.com", "leetcode.cn"]
                        is_legitimate = any(domain in requested_url for domain in legitimate_domains)
                        
                        assert is_legitimate, f"Suspicious outbound request detected: {requested_url}"

    def test_ssrf_via_file_upload(self, client):
        """Test SSRF prevention in file upload functionality."""
        # Test file upload with SSRF payloads (if file upload exists)
        
        # Test SVG files with external references
        malicious_svg = """<?xml version="1.0" encoding="UTF-8"?>
        <svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
            <image xlink:href="http://internal.server/secret"/>
        </svg>"""
        
        # Test XML files with external entities
        malicious_xml = """<?xml version="1.0" encoding="UTF-8"?>
        <!DOCTYPE root [
            <!ENTITY xxe SYSTEM "http://169.254.169.254/latest/meta-data/">
        ]>
        <root>&xxe;</root>"""
        
        file_tests = [
            ("malicious.svg", malicious_svg, "image/svg+xml"),
            ("malicious.xml", malicious_xml, "application/xml")
        ]
        
        for filename, content, content_type in file_tests:
            # Test file upload endpoints
            upload_endpoints = ["/upload", "/import", "/avatar"]
            
            for endpoint in upload_endpoints:
                files = {"file": (filename, content, content_type)}
                response = client.post(endpoint, files=files)
                
                # Should either not exist or reject malicious files
                if response.status_code == 200:
                    try:
                        data = response.json()
                        
                        # Should not indicate successful processing of malicious content
                        if data.get("success") is True:
                            # Should have validation errors for malicious files
                            assert "error" in str(data).lower() or "invalid" in str(data).lower(), f"Malicious file processed: {filename}"
                            
                    except ValueError:
                        pass
                else:
                    # Rejection or non-existence is expected
                    assert response.status_code in [404, 400, 403, 413, 415, 422]

    def test_ssrf_via_webhook_validation(self, client):
        """Test SSRF prevention in webhook validation functionality."""
        # Test webhook endpoints that might validate URLs
        webhook_endpoints = [
            "/webhook/validate",
            "/callback/test",
            "/notify/check"
        ]
        
        malicious_webhooks = [
            "http://localhost:8080/admin",
            "http://169.254.169.254/latest/meta-data/",
            "http://internal.company.com/api"
        ]
        
        for endpoint in webhook_endpoints:
            for webhook_url in malicious_webhooks:
                # Test POST with webhook URL
                response = client.post(
                    endpoint,
                    json={"url": webhook_url, "webhook": webhook_url, "callback": webhook_url}
                )
                
                # Should not validate malicious webhooks
                if response.status_code == 200:
                    try:
                        data = response.json()
                        
                        # Should not indicate successful validation
                        if data.get("valid") is True or data.get("success") is True:
                            assert False, f"Malicious webhook validated: {webhook_url} at {endpoint}"
                        
                        # Should indicate validation failure
                        validation_indicators = ["invalid", "blocked", "forbidden", "error"]
                        response_str = str(data).lower()
                        
                        has_validation_error = any(indicator in response_str for indicator in validation_indicators)
                        assert has_validation_error, f"No validation error for malicious webhook: {webhook_url}"
                        
                    except ValueError:
                        pass
                else:
                    # Rejection is acceptable
                    assert response.status_code in [404, 400, 403, 422]

    def test_ssrf_prevention_in_api_proxy(self, client):
        """Test SSRF prevention in API proxy functionality."""
        # Test if the application acts as a proxy to LeetCode API
        
        # Test direct access to LeetCode API through our proxy
        leetcode_endpoints = [
            "/api/leetcode/graphql",
            "/proxy/leetcode",
            "/leetcode/api"
        ]
        
        for endpoint in leetcode_endpoints:
            # Test with malicious GraphQL query
            malicious_query = {
                "query": "query { __schema { types { name } } }",
                "variables": {},
                "extensions": {
                    "url": "http://internal.server/graphql"  # Try to redirect
                }
            }
            
            response = client.post(endpoint, json=malicious_query)
            
            # Should not allow redirection of GraphQL requests
            if response.status_code == 200:
                try:
                    data = response.json()
                    
                    # Should not contain internal server responses
                    internal_indicators = ["internal", "admin", "system", "config"]
                    response_str = str(data).lower()
                    
                    for indicator in internal_indicators:
                        if indicator in response_str:
                            # Should be legitimate LeetCode response, not internal server
                            assert "leetcode" in response_str or "error" in response_str, f"Internal server access via proxy: {endpoint}"
                            
                except ValueError:
                    pass

    def test_network_timeout_protection(self, client):
        """Test that network requests have proper timeout protection."""
        # Test endpoints that might make external requests
        
        with patch('httpx.AsyncClient.post') as mock_post:
            # Simulate slow external service
            mock_post.side_effect = httpx.TimeoutException("Request timed out")
            
            # Test endpoints that might be affected by slow external services
            timeout_test_endpoints = [
                "/testuser",
                "/dailyProblem",
                "/problems"
            ]
            
            for endpoint in timeout_test_endpoints:
                import time
                start_time = time.time()
                
                response = client.get(endpoint)
                
                end_time = time.time()
                request_duration = end_time - start_time
                
                # Should handle timeouts gracefully and not hang
                assert request_duration < 30, f"Request hung for too long: {request_duration}s"
                
                # Should return appropriate error for timeout
                if response.status_code == 503:
                    try:
                        data = response.json()
                        assert data.get("success") is False
                        assert "error" in str(data).lower()
                    except ValueError:
                        pass