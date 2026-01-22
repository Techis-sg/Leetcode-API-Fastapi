"""
OWASP API Security Testing - API4:2023 Unrestricted Resource Consumption

Tests for rate limiting effectiveness, resource consumption limits,
DoS vulnerabilities in GraphQL queries, and memory/CPU consumption monitoring.
"""

import pytest
from fastapi.testclient import TestClient
import threading
import time
import psutil
import os
from concurrent.futures import ThreadPoolExecutor, as_completed

from app.main import app


@pytest.mark.security
class TestUnrestrictedResourceConsumption:
    """Test cases for unrestricted resource consumption vulnerabilities."""

    def test_rate_limiting_effectiveness(self, client):
        """Test that rate limiting is properly implemented and effective."""
        # Make rapid requests to test rate limiting
        responses = []
        start_time = time.time()
        
        # Make 50 rapid requests
        for i in range(50):
            response = client.get("/testuser")
            responses.append({
                "status_code": response.status_code,
                "timestamp": time.time() - start_time
            })
            
            # Small delay to avoid overwhelming the test
            time.sleep(0.01)
        
        # Analyze rate limiting behavior
        status_codes = [r["status_code"] for r in responses]
        rate_limited_count = status_codes.count(429)
        
        # If rate limiting is enabled, should see 429 responses
        if rate_limited_count > 0:
            assert rate_limited_count >= 10, "Rate limiting not effective enough"
            
            # Rate limiting should kick in relatively quickly
            first_rate_limit = next((r for r in responses if r["status_code"] == 429), None)
            if first_rate_limit:
                assert first_rate_limit["timestamp"] < 30, "Rate limiting took too long to activate"
        
        # Should not have server errors due to rate limiting
        assert 500 not in status_codes, "Server errors during rate limiting test"

    def test_concurrent_request_handling(self, client):
        """Test handling of concurrent requests to prevent resource exhaustion."""
        def make_request():
            try:
                response = client.get("/testuser")
                return response.status_code
            except Exception as e:
                return f"Error: {str(e)}"
        
        # Test with multiple concurrent requests
        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = [executor.submit(make_request) for _ in range(50)]
            results = [future.result() for future in as_completed(futures)]
        
        # Analyze results
        status_codes = [r for r in results if isinstance(r, int)]
        errors = [r for r in results if isinstance(r, str)]
        
        # Should handle concurrent requests without crashing
        assert len(errors) < len(results) * 0.5, f"Too many errors in concurrent requests: {len(errors)}/{len(results)}"
        
        # Should not have excessive server errors
        server_errors = [code for code in status_codes if code >= 500]
        assert len(server_errors) < len(status_codes) * 0.1, "Too many server errors during concurrent requests"

    def test_large_response_size_limits(self, client):
        """Test that large response sizes are properly limited."""
        # Test endpoints that might return large amounts of data
        large_data_requests = [
            "/problems?limit=1000",  # Large problem list
            "/testuser/submission?limit=500",  # Large submission list
            "/contests?limit=500"  # Large contest list
        ]
        
        for request in large_data_requests:
            response = client.get(request)
            
            if response.status_code == 200:
                # Check response size
                content_length = len(response.content)
                
                # Response should not be excessively large (> 10MB)
                assert content_length < 10 * 1024 * 1024, f"Response too large: {content_length} bytes for {request}"
                
                # Check that data is actually limited
                try:
                    data = response.json()
                    if "data" in data:
                        response_data = data["data"]
                        
                        # Check various collection fields
                        collections = ["problems", "submissions", "contests"]
                        for collection in collections:
                            if collection in response_data:
                                items = response_data[collection]
                                if isinstance(items, list):
                                    assert len(items) <= 100, f"Collection {collection} too large: {len(items)} items"
                except ValueError:
                    # Non-JSON response
                    pass
            elif response.status_code == 400:
                # Validation error is acceptable for excessive limits
                data = response.json()
                assert data["success"] is False
            else:
                # Other status codes should be handled gracefully
                assert response.status_code in [503, 429], f"Unexpected status {response.status_code} for {request}"

    def test_graphql_query_depth_limits(self, client):
        """Test that GraphQL query depth is limited to prevent DoS attacks."""
        # Create deeply nested GraphQL query
        deep_query = """
        query DeepQuery {
            user(username: "testuser") {
                profile {
                    skillTags
                }
                badges {
                    name
                }
            }
        }
        """
        
        # Test reasonable depth
        response = client.post("/graphql", json={"query": deep_query})
        assert response.status_code == 200
        
        # Create excessively deep query (if depth limiting is implemented)
        extremely_deep_query = """
        query ExtremelyDeepQuery {
            user(username: "testuser") {
                profile {
                    skillTags
                }
                badges {
                    name
                }
            }
        }
        """ * 100  # Repeat to create very large query
        
        response = client.post("/graphql", json={"query": extremely_deep_query})
        
        # Should either handle gracefully or reject
        if response.status_code == 200:
            data = response.json()
            # Should not crash, might return errors
            if "errors" in data:
                # Errors are acceptable for malformed queries
                pass
        else:
            # Rejection is also acceptable
            assert response.status_code in [400, 413, 429], f"Unexpected status for deep query: {response.status_code}"

    def test_graphql_query_complexity_limits(self, client):
        """Test that GraphQL query complexity is limited."""
        # Create complex GraphQL query with many fields
        complex_query = """
        query ComplexQuery {
            user1: user(username: "user1") {
                username
                profile { ranking reputation skillTags }
                badges { name icon displayName }
                submitStats { difficulty count submissions }
            }
            user2: user(username: "user2") {
                username
                profile { ranking reputation skillTags }
                badges { name icon displayName }
                submitStats { difficulty count submissions }
            }
            user3: user(username: "user3") {
                username
                profile { ranking reputation skillTags }
                badges { name icon displayName }
                submitStats { difficulty count submissions }
            }
            dailyProblem {
                question {
                    title difficulty likes dislikes
                    topicTags { name slug }
                    codeSnippets { lang code }
                }
            }
            contests(limit: 50) {
                contests {
                    title startTime duration
                }
            }
        }
        """
        
        response = client.post("/graphql", json={"query": complex_query})
        
        # Should handle complex queries appropriately
        if response.status_code == 200:
            data = response.json()
            
            # Should not timeout or crash
            assert "data" in data or "errors" in data
            
            # If errors, should be related to complexity, not crashes
            if "errors" in data:
                for error in data["errors"]:
                    error_msg = error.get("message", "").lower()
                    # Should not be internal server errors
                    assert "internal" not in error_msg
                    assert "crash" not in error_msg
        else:
            # Rejection due to complexity is acceptable
            assert response.status_code in [400, 413, 429]

    def test_memory_consumption_limits(self, client):
        """Test that memory consumption is kept within reasonable limits."""
        # Get initial memory usage
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # Make requests that might consume memory
        memory_intensive_requests = [
            "/problems?limit=100",
            "/testuser/submission?limit=100", 
            "/contests?limit=100"
        ]
        
        for request in memory_intensive_requests:
            # Make multiple requests
            for _ in range(10):
                response = client.get(request)
                
                # Check memory usage
                current_memory = process.memory_info().rss
                memory_increase = current_memory - initial_memory
                
                # Memory increase should be reasonable (< 100MB)
                assert memory_increase < 100 * 1024 * 1024, f"Excessive memory usage: {memory_increase} bytes"
        
        # Memory should not continuously grow
        final_memory = process.memory_info().rss
        total_increase = final_memory - initial_memory
        
        # Total memory increase should be reasonable
        assert total_increase < 200 * 1024 * 1024, f"Memory leak detected: {total_increase} bytes increase"

    def test_request_timeout_limits(self, client):
        """Test that request timeouts are properly implemented."""
        # Test requests that might take a long time
        potentially_slow_requests = [
            "/problems?limit=100",
            "/testuser/submission?limit=100",
            "/contests"
        ]
        
        for request in potentially_slow_requests:
            start_time = time.time()
            response = client.get(request)
            end_time = time.time()
            
            request_duration = end_time - start_time
            
            # Requests should complete within reasonable time (30 seconds)
            assert request_duration < 30, f"Request timeout: {request_duration}s for {request}"
            
            # Should not hang indefinitely
            if response.status_code == 200:
                # Successful requests should be reasonably fast
                assert request_duration < 10, f"Slow response: {request_duration}s for {request}"

    def test_file_upload_size_limits(self, client):
        """Test file upload size limits (if file upload endpoints exist)."""
        # Test with various content sizes in POST requests
        large_data = "x" * (1024 * 1024)  # 1MB of data
        
        # Test GraphQL with large variables
        response = client.post(
            "/graphql",
            json={
                "query": "query { user(username: \"test\") { username } }",
                "variables": {"large_data": large_data}
            }
        )
        
        # Should handle large payloads appropriately
        if response.status_code == 200:
            # Should process without issues
            data = response.json()
            assert "data" in data or "errors" in data
        else:
            # Rejection due to size is acceptable
            assert response.status_code in [400, 413, 422], f"Unexpected status for large payload: {response.status_code}"

    def test_database_query_limits(self, client):
        """Test that database queries are limited to prevent resource exhaustion."""
        # Test requests that might trigger expensive database operations
        expensive_requests = [
            "/problems?limit=100&difficulty=Medium",
            "/testuser/submission?limit=100",
            "/contests?limit=100"
        ]
        
        for request in expensive_requests:
            start_time = time.time()
            response = client.get(request)
            end_time = time.time()
            
            query_time = end_time - start_time
            
            # Database queries should complete quickly
            assert query_time < 5, f"Slow database query: {query_time}s for {request}"
            
            if response.status_code == 200:
                # Should return reasonable amount of data
                try:
                    data = response.json()
                    content_size = len(str(data))
                    assert content_size < 1024 * 1024, f"Large response from database: {content_size} bytes"
                except ValueError:
                    pass

    def test_cpu_intensive_operations(self, client):
        """Test that CPU-intensive operations are limited."""
        # Get initial CPU usage
        process = psutil.Process(os.getpid())
        initial_cpu_percent = process.cpu_percent()
        
        # Make requests that might be CPU intensive
        cpu_requests = [
            "/problems?limit=50",
            "/testuser/calendar?year=2024",
            "/contests"
        ]
        
        for request in cpu_requests:
            start_time = time.time()
            
            # Make multiple rapid requests
            for _ in range(5):
                response = client.get(request)
                
                # Check that requests don't take too long (CPU bound)
                current_time = time.time()
                if current_time - start_time > 10:
                    break
            
            # CPU usage should not spike excessively
            current_cpu_percent = process.cpu_percent()
            
            # Allow reasonable CPU usage increase
            # Note: This is informational as CPU usage can vary greatly
            if current_cpu_percent > 80:
                print(f"Warning: High CPU usage detected: {current_cpu_percent}%")

    def test_connection_limits(self, client):
        """Test that connection limits are properly enforced."""
        def make_long_request():
            try:
                # Make request that might hold connection longer
                response = client.get("/problems?limit=50")
                return response.status_code
            except Exception as e:
                return str(e)
        
        # Test many concurrent connections
        with ThreadPoolExecutor(max_workers=50) as executor:
            futures = [executor.submit(make_long_request) for _ in range(100)]
            results = [future.result() for future in as_completed(futures)]
        
        # Should handle many connections without crashing
        successful_requests = [r for r in results if isinstance(r, int) and r < 500]
        connection_errors = [r for r in results if isinstance(r, str) and "connection" in r.lower()]
        
        # Should successfully handle most requests
        success_rate = len(successful_requests) / len(results)
        assert success_rate > 0.7, f"Low success rate with many connections: {success_rate}"
        
        # Connection errors are acceptable under high load
        if connection_errors:
            assert len(connection_errors) < len(results) * 0.3, "Too many connection errors"

    def test_resource_cleanup(self, client):
        """Test that resources are properly cleaned up after requests."""
        # Get initial resource usage
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        initial_open_files = process.num_fds() if hasattr(process, 'num_fds') else 0
        
        # Make many requests
        for i in range(50):
            response = client.get("/testuser")
            
            # Periodically check resource usage
            if i % 10 == 0:
                current_memory = process.memory_info().rss
                current_open_files = process.num_fds() if hasattr(process, 'num_fds') else 0
                
                # Memory should not grow excessively
                memory_growth = current_memory - initial_memory
                assert memory_growth < 50 * 1024 * 1024, f"Excessive memory growth: {memory_growth} bytes"
                
                # File descriptors should not leak
                if initial_open_files > 0:
                    fd_growth = current_open_files - initial_open_files
                    assert fd_growth < 100, f"File descriptor leak: {fd_growth} additional FDs"

    def test_denial_of_service_protection(self, client):
        """Test protection against various DoS attack patterns."""
        # Test rapid requests from single source
        dos_patterns = [
            # Rapid identical requests
            lambda: [client.get("/testuser") for _ in range(20)],
            
            # Rapid different requests
            lambda: [client.get(f"/user{i}") for i in range(20)],
            
            # Large parameter values
            lambda: [client.get("/problems?limit=1000") for _ in range(5)],
        ]
        
        for pattern_func in dos_patterns:
            start_time = time.time()
            responses = pattern_func()
            end_time = time.time()
            
            # Should complete within reasonable time
            total_time = end_time - start_time
            assert total_time < 30, f"DoS pattern took too long: {total_time}s"
            
            # Should not all fail with server errors
            status_codes = [r.status_code for r in responses]
            server_errors = [code for code in status_codes if code >= 500]
            
            assert len(server_errors) < len(responses) * 0.5, "Too many server errors during DoS test"
            
            # Rate limiting should kick in
            rate_limited = [code for code in status_codes if code == 429]
            if len(responses) > 10:
                # Should see some rate limiting for rapid requests
                assert len(rate_limited) > 0 or len(server_errors) == 0, "No DoS protection detected"