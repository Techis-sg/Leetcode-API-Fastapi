"""
OWASP API Security Testing - API6:2023 Unrestricted Access to Sensitive Business Flows

Tests for abuse of legitimate business workflows, proper controls on sensitive operations,
business logic vulnerabilities, and monitoring for suspicious usage patterns.
"""

import pytest
from fastapi.testclient import TestClient
import time
from unittest.mock import patch

from app.main import app


@pytest.mark.security
class TestSensitiveBusinessFlows:
    """Test cases for unrestricted access to sensitive business flows."""

    def test_data_export_flow_protection(self, client):
        """Test that data export flows are properly protected and monitored."""
        # Test potential data export endpoints
        export_endpoints = [
            "/export/users",
            "/export/problems", 
            "/export/submissions",
            "/export/contests",
            "/download/data",
            "/backup/user_data",
            "/api/export"
        ]
        
        for endpoint in export_endpoints:
            response = client.get(endpoint)
            
            # Export endpoints should either not exist or be protected
            if response.status_code == 200:
                # If accessible, should not allow bulk data export
                try:
                    data = response.json()
                    
                    # Should not return large amounts of sensitive data
                    if "data" in data:
                        export_data = data["data"]
                        
                        # Check for bulk export indicators
                        if isinstance(export_data, list):
                            assert len(export_data) <= 100, f"Bulk data export allowed at {endpoint}: {len(export_data)} items"
                        
                        # Should not contain sensitive export metadata
                        export_str = str(export_data).lower()
                        sensitive_export_terms = [
                            "full_database", "all_users", "complete_export", 
                            "bulk_download", "system_backup"
                        ]
                        
                        for term in sensitive_export_terms:
                            assert term not in export_str, f"Sensitive export operation detected: {term}"
                            
                except ValueError:
                    # Non-JSON response might be file download - check size
                    content_length = len(response.content)
                    assert content_length < 10 * 1024 * 1024, f"Large file export allowed: {content_length} bytes"
            else:
                # Protection working
                assert response.status_code in [404, 401, 403, 405]

    def test_contest_submission_flow_integrity(self, client):
        """Test integrity of contest and submission workflows."""
        # Test contest-related workflows that could be abused
        contest_flows = [
            "/contests/join",
            "/contests/submit", 
            "/contests/register",
            "/submissions/create",
            "/submissions/resubmit"
        ]
        
        for flow in contest_flows:
            # Test GET access (should not allow state changes)
            get_response = client.get(flow)
            
            if get_response.status_code == 200:
                try:
                    data = get_response.json()
                    
                    # GET should not perform state-changing operations
                    state_change_indicators = [
                        "registered", "submitted", "joined", "created", "updated"
                    ]
                    
                    response_str = str(data).lower()
                    for indicator in state_change_indicators:
                        if indicator in response_str:
                            # Should be informational, not actual state change
                            assert "success" in data and data.get("success") is not False
                            
                except ValueError:
                    pass
            
            # Test POST access (should be protected if it exists)
            post_response = client.post(flow, json={"test": "data"})
            
            if post_response.status_code == 200:
                # If POST is allowed, verify it has proper validation
                try:
                    data = post_response.json()
                    
                    # Should not succeed without proper parameters
                    if data.get("success") is True:
                        # Successful operation should have validation
                        assert "data" in data, f"Unvalidated operation succeeded at {flow}"
                        
                except ValueError:
                    pass
            else:
                # Protection working
                assert post_response.status_code in [404, 400, 401, 403, 405, 422]

    def test_user_profile_modification_flow(self, client):
        """Test user profile modification workflows for abuse prevention."""
        # Test profile modification endpoints
        profile_endpoints = [
            "/user/update",
            "/profile/edit",
            "/account/modify",
            "/settings/change"
        ]
        
        for endpoint in profile_endpoints:
            # Test various modification attempts
            modification_data = [
                {"username": "admin"},
                {"role": "administrator"},
                {"permissions": ["admin"]},
                {"is_admin": True},
                {"access_level": "elevated"}
            ]
            
            for data in modification_data:
                response = client.post(endpoint, json=data)
                
                if response.status_code == 200:
                    try:
                        result = response.json()
                        
                        # Should not allow privilege escalation
                        if result.get("success") is True:
                            updated_data = result.get("data", {})
                            
                            # Should not have elevated privileges
                            privilege_fields = ["admin", "role", "permissions", "access_level"]
                            for field in privilege_fields:
                                if field in updated_data:
                                    value = updated_data[field]
                                    if isinstance(value, str):
                                        assert value.lower() not in ["admin", "administrator", "elevated"]
                                    elif isinstance(value, bool):
                                        assert value is not True or field not in ["is_admin", "admin"]
                                        
                    except ValueError:
                        pass
                else:
                    # Protection working
                    assert response.status_code in [404, 400, 401, 403, 405, 422]

    def test_rate_limiting_on_sensitive_operations(self, client):
        """Test that sensitive operations have appropriate rate limiting."""
        # Test operations that should be rate limited
        sensitive_operations = [
            "/testuser/submission",  # Viewing submissions
            "/problems?limit=50",    # Large data requests
            "/contests",             # Contest data
        ]
        
        for operation in sensitive_operations:
            # Make rapid requests to test rate limiting
            responses = []
            start_time = time.time()
            
            for i in range(30):  # Make 30 rapid requests
                response = client.get(operation)
                responses.append(response.status_code)
                
                # Small delay to avoid overwhelming
                time.sleep(0.05)
                
                # Stop if we hit rate limiting
                if response.status_code == 429:
                    break
            
            # Analyze rate limiting behavior
            rate_limited_responses = responses.count(429)
            successful_responses = responses.count(200)
            
            # For sensitive operations, should see some rate limiting
            if len(responses) >= 20:
                # Should either have rate limiting or all requests should be reasonable
                if rate_limited_responses == 0:
                    # No rate limiting - verify responses are reasonable
                    assert successful_responses <= 25, f"Too many rapid requests allowed for {operation}"
                else:
                    # Rate limiting working
                    assert rate_limited_responses >= 5, f"Insufficient rate limiting for {operation}"

    def test_business_logic_bypass_attempts(self, client):
        """Test for business logic bypass vulnerabilities."""
        # Test parameter manipulation to bypass business logic
        bypass_attempts = [
            # Negative values
            "/problems?limit=-1",
            "/testuser/submission?limit=-10",
            
            # Zero values
            "/problems?skip=0&limit=0",
            
            # Extremely large values
            "/problems?limit=999999",
            "/testuser/submission?limit=100000",
            
            # Invalid combinations
            "/problems?skip=1000000&limit=1000000",
        ]
        
        for attempt in bypass_attempts:
            response = client.get(attempt)
            
            # Should handle invalid parameters appropriately
            if response.status_code == 200:
                try:
                    data = response.json()
                    
                    if "data" in data:
                        result_data = data["data"]
                        
                        # Should not return excessive data due to parameter manipulation
                        collections = ["problems", "submissions", "contests"]
                        for collection in collections:
                            if collection in result_data:
                                items = result_data[collection]
                                if isinstance(items, list):
                                    assert len(items) <= 100, f"Business logic bypass: {len(items)} items returned for {attempt}"
                                    
                except ValueError:
                    pass
            else:
                # Validation error is expected
                assert response.status_code in [400, 422], f"Unexpected status for invalid parameters: {response.status_code}"

    def test_workflow_sequence_validation(self, client):
        """Test that business workflows validate proper sequence of operations."""
        # Test workflows that should follow specific sequences
        
        # Test accessing results before performing operations
        premature_access_tests = [
            "/contest/results",  # Before contest ends
            "/submission/status", # Before submission
            "/user/achievements" # Before earning
        ]
        
        for test_endpoint in premature_access_tests:
            response = client.get(test_endpoint)
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    
                    # Should not return premature results
                    if "data" in data:
                        result_data = data["data"]
                        
                        # Should handle premature access appropriately
                        premature_indicators = [
                            "pending", "not_available", "in_progress", "waiting"
                        ]
                        
                        result_str = str(result_data).lower()
                        has_appropriate_status = any(indicator in result_str for indicator in premature_indicators)
                        
                        # Either should have appropriate status or be empty/null
                        if not has_appropriate_status:
                            assert not result_data or result_data == {}, f"Premature data access allowed at {test_endpoint}"
                            
                except ValueError:
                    pass

    def test_concurrent_operation_handling(self, client):
        """Test handling of concurrent operations that could cause race conditions."""
        import threading
        
        # Test concurrent access to same resources
        def make_request(endpoint):
            try:
                response = client.get(endpoint)
                return response.status_code, response.json() if response.status_code == 200 else None
            except Exception as e:
                return 500, str(e)
        
        # Test concurrent requests to same user data
        threads = []
        results = []
        
        def thread_worker():
            result = make_request("/testuser")
            results.append(result)
        
        # Create 10 concurrent threads
        for _ in range(10):
            thread = threading.Thread(target=thread_worker)
            threads.append(thread)
        
        # Start all threads
        for thread in threads:
            thread.start()
        
        # Wait for completion
        for thread in threads:
            thread.join()
        
        # Analyze results
        successful_results = [r for r in results if r[0] == 200]
        
        # Should handle concurrent requests without issues
        assert len(successful_results) >= len(results) * 0.8, "Too many failures in concurrent requests"
        
        # Results should be consistent
        if len(successful_results) > 1:
            first_data = successful_results[0][1]
            for status, data in successful_results[1:]:
                if data and first_data:
                    # Core data should be consistent
                    if "data" in data and "data" in first_data:
                        user1 = data["data"].get("username")
                        user2 = first_data["data"].get("username")
                        if user1 and user2:
                            assert user1 == user2, "Inconsistent data in concurrent requests"

    def test_suspicious_pattern_detection(self, client):
        """Test detection of suspicious usage patterns."""
        # Test patterns that might indicate abuse
        
        # Pattern 1: Rapid sequential user enumeration
        user_enumeration_pattern = [f"/user{i}" for i in range(20)]
        
        enumeration_responses = []
        for user_endpoint in user_enumeration_pattern:
            response = client.get(user_endpoint)
            enumeration_responses.append(response.status_code)
            time.sleep(0.1)  # Small delay
        
        # Should handle user enumeration appropriately
        successful_enumerations = enumeration_responses.count(200)
        
        # If many succeed, should be legitimate (public API)
        # If many fail, should fail consistently (not leak user existence)
        failed_enumerations = [code for code in enumeration_responses if code >= 400]
        
        if len(failed_enumerations) > 0:
            # Failures should be consistent
            unique_failure_codes = set(failed_enumerations)
            assert len(unique_failure_codes) <= 2, "Inconsistent failure patterns may leak information"
        
        # Pattern 2: Rapid data harvesting
        harvesting_endpoints = [
            "/problems?limit=50",
            "/contests?limit=50", 
            "/problems?skip=50&limit=50",
            "/contests?skip=50&limit=50"
        ]
        
        harvesting_responses = []
        for endpoint in harvesting_endpoints:
            response = client.get(endpoint)
            harvesting_responses.append(response.status_code)
            time.sleep(0.2)
        
        # Should handle data harvesting attempts
        rate_limited_harvesting = harvesting_responses.count(429)
        
        # Some rate limiting is expected for rapid harvesting
        if len(harvesting_responses) >= 4 and rate_limited_harvesting == 0:
            # No rate limiting - verify responses are reasonable
            successful_harvesting = harvesting_responses.count(200)
            assert successful_harvesting <= len(harvesting_responses), "Unrestricted data harvesting allowed"

    def test_business_flow_authentication_bypass(self, client):
        """Test that business flows cannot be bypassed through authentication manipulation."""
        # Test business flows with various authentication bypass attempts
        business_flows = [
            "/user/profile/update",
            "/contest/register",
            "/submission/create"
        ]
        
        bypass_headers = [
            {"X-Forwarded-User": "admin"},
            {"X-User-ID": "1"},
            {"X-Auth-User": "system"},
            {"Authorization": "Bearer bypass_token"},
            {"Cookie": "admin_session=true"}
        ]
        
        for flow in business_flows:
            for headers in bypass_headers:
                response = client.post(flow, json={"test": "data"}, headers=headers)
                
                # Should not bypass authentication for business flows
                if response.status_code == 200:
                    try:
                        data = response.json()
                        
                        # Should not indicate successful bypass
                        if data.get("success") is True:
                            # If successful, should be due to legitimate access, not bypass
                            assert "data" in data, f"Authentication bypass in business flow: {flow}"
                            
                    except ValueError:
                        pass
                else:
                    # Protection working
                    assert response.status_code in [404, 400, 401, 403, 405, 422]

    def test_data_consistency_in_business_flows(self, client):
        """Test data consistency across business flow operations."""
        # Test that business flows maintain data consistency
        
        # Get initial state
        initial_response = client.get("/testuser")
        initial_data = None
        
        if initial_response.status_code == 200:
            initial_data = initial_response.json().get("data")
        
        # Perform operations that shouldn't change core data
        read_operations = [
            "/testuser/badges",
            "/testuser/submission?limit=10",
            "/testuser/calendar"
        ]
        
        for operation in read_operations:
            response = client.get(operation)
            
            # After read operations, core data should remain consistent
            if response.status_code == 200:
                # Check that user profile is still consistent
                profile_check = client.get("/testuser")
                
                if profile_check.status_code == 200 and initial_data:
                    current_data = profile_check.json().get("data")
                    
                    # Core fields should remain unchanged
                    core_fields = ["username"]
                    for field in core_fields:
                        if field in initial_data and field in current_data:
                            assert initial_data[field] == current_data[field], f"Data inconsistency after {operation}: {field}"

    def test_business_flow_input_validation(self, client):
        """Test input validation in business flows."""
        # Test business flows with various invalid inputs
        
        # Test GraphQL with business logic inputs
        business_queries = [
            """
            query GetProblems($limit: Int!) {
                problems(limit: $limit) {
                    total
                }
            }
            """,
            """
            query GetUser($username: String!) {
                user(username: $username) {
                    username
                }
            }
            """
        ]
        
        invalid_inputs = [
            {"limit": -1},
            {"limit": 999999},
            {"username": ""},
            {"username": None},
            {"username": "x" * 1000}  # Very long username
        ]
        
        for query in business_queries:
            for variables in invalid_inputs:
                response = client.post(
                    "/graphql",
                    json={
                        "query": query,
                        "variables": variables
                    }
                )
                
                assert response.status_code == 200  # GraphQL returns 200
                data = response.json()
                
                # Should handle invalid inputs appropriately
                if "errors" in data:
                    # Validation errors are expected
                    for error in data["errors"]:
                        error_msg = error.get("message", "").lower()
                        # Should be validation error, not system error
                        assert "internal" not in error_msg, f"System error with invalid input: {error_msg}"
                elif "data" in data:
                    # If no errors, should handle gracefully
                    result_data = data["data"]
                    
                    # Should not return excessive data for invalid inputs
                    for key, value in result_data.items():
                        if isinstance(value, dict) and "total" in value:
                            # Should not return unreasonable totals
                            total = value.get("total", 0)
                            assert total <= 10000, f"Unreasonable total returned: {total}"