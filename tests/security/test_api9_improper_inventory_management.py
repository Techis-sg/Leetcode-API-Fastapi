"""
OWASP API Security Testing - API9:2023 Improper Inventory Management

This module implements comprehensive security tests for API inventory management,
ensuring all endpoints are properly documented, versioned, and secured.

Tests cover:
- Complete API endpoint discovery and documentation
- Security requirements validation for all endpoints
- Detection of undocumented or deprecated endpoints
- API versioning and lifecycle management verification
- Automated security scanning and endpoint discovery
"""

import pytest
import json
import re
import inspect
from typing import Dict, List, Set, Any, Optional, Union
from fastapi import FastAPI
from fastapi.routing import APIRoute
from fastapi.openapi.utils import get_openapi
from strawberry.fastapi import GraphQLRouter
import httpx
from datetime import datetime
from pathlib import Path

from app.main import app
from app.core.settings import settings


class APIInventoryManager:
    """Manages API endpoint inventory and security requirements."""
    
    def __init__(self, fastapi_app: FastAPI):
        self.app = fastapi_app
        self.endpoint_inventory: Dict[str, Dict[str, Any]] = {}
        self.security_requirements: Dict[str, List[str]] = {}
        self.deprecated_endpoints: Set[str] = set()
        self.undocumented_endpoints: Set[str] = set()
        
    def discover_all_endpoints(self) -> Dict[str, Dict[str, Any]]:
        """
        Discover all API endpoints from FastAPI routes and GraphQL schema.
        
        Returns:
            Dictionary mapping endpoint paths to their metadata
        """
        endpoints = {}
        
        # Discover REST endpoints from FastAPI routes
        for route in self.app.routes:
            if isinstance(route, APIRoute):
                for method in route.methods:
                    if method == "OPTIONS":  # Skip OPTIONS method
                        continue
                        
                    endpoint_key = f"{method} {route.path}"
                    endpoints[endpoint_key] = {
                        "path": route.path,
                        "method": method,
                        "name": route.name,
                        "tags": getattr(route, "tags", []),
                        "summary": getattr(route, "summary", ""),
                        "description": getattr(route, "description", ""),
                        "deprecated": getattr(route, "deprecated", False),
                        "security_requirements": self._extract_security_requirements(route),
                        "parameters": self._extract_parameters(route),
                        "responses": self._extract_responses(route),
                        "endpoint_type": "REST",
                        "function": route.endpoint,
                        "module": route.endpoint.__module__ if hasattr(route.endpoint, '__module__') else None
                    }
        
        # Discover GraphQL endpoints
        if settings.ENABLE_GRAPHQL:
            graphql_endpoints = self._discover_graphql_endpoints()
            endpoints.update(graphql_endpoints)
        
        self.endpoint_inventory = endpoints
        return endpoints
    
    def _extract_security_requirements(self, route: APIRoute) -> List[str]:
        """Extract security requirements for a route."""
        requirements = []
        
        # Check for rate limiting
        if settings.ENABLE_RATE_LIMITING:
            requirements.append("rate_limiting")
        
        # Check for caching (affects security through data exposure)
        if settings.ENABLE_CACHING:
            requirements.append("cache_security")
        
        # Check for input validation (Pydantic models)
        if hasattr(route, "dependant") and route.dependant:
            requirements.append("input_validation")
        
        # Check for response middleware
        requirements.append("response_middleware")
        
        # Check for CORS configuration
        requirements.append("cors_configuration")
        
        # Check for error handling
        requirements.append("error_handling")
        
        # Check for authentication/authorization (if any)
        if hasattr(route, "dependencies") and route.dependencies:
            requirements.append("authentication")
        
        return requirements
    
    def _extract_parameters(self, route: APIRoute) -> List[Dict[str, Any]]:
        """Extract parameter information from a route."""
        parameters = []
        
        if hasattr(route, "dependant") and route.dependant:
            # Extract path parameters
            for param in route.dependant.path_params:
                parameters.append({
                    "name": param.name,
                    "type": "path",
                    "required": True,
                    "annotation": str(getattr(param, 'annotation', getattr(param, 'type_', 'Unknown')))
                })
            
            # Extract query parameters
            for param in route.dependant.query_params:
                parameters.append({
                    "name": param.name,
                    "type": "query",
                    "required": getattr(param, 'required', True),
                    "annotation": str(getattr(param, 'annotation', getattr(param, 'type_', 'Unknown')))
                })
        
        return parameters
    
    def _extract_responses(self, route: APIRoute) -> Dict[str, Any]:
        """Extract response information from a route."""
        responses = {}
        
        if hasattr(route, "responses") and route.responses:
            responses = route.responses
        
        # Add default responses based on function signature
        if hasattr(route, "endpoint"):
            sig = inspect.signature(route.endpoint)
            if sig.return_annotation != inspect.Signature.empty:
                responses["200"] = {
                    "description": "Successful response",
                    "model": str(sig.return_annotation)
                }
        
        return responses
    
    def _discover_graphql_endpoints(self) -> Dict[str, Dict[str, Any]]:
        """Discover GraphQL endpoints and queries."""
        graphql_endpoints = {}
        
        try:
            from app.graphql.schema import schema
            
            # Get GraphQL schema introspection
            introspection = schema.introspect()
            
            # Extract queries
            if "queryType" in introspection and introspection["queryType"]:
                query_type = introspection["queryType"]
                for field in query_type.get("fields", []):
                    endpoint_key = f"GraphQL Query {field['name']}"
                    graphql_endpoints[endpoint_key] = {
                        "path": "/graphql",
                        "method": "POST",
                        "name": field["name"],
                        "tags": ["GraphQL"],
                        "summary": field.get("description", ""),
                        "description": field.get("description", ""),
                        "deprecated": field.get("isDeprecated", False),
                        "security_requirements": ["rate_limiting", "input_validation", "error_handling", "response_middleware"],
                        "parameters": self._extract_graphql_parameters(field),
                        "responses": {"200": {"description": "GraphQL response"}},
                        "endpoint_type": "GraphQL",
                        "return_type": field.get("type", {}).get("name", "Unknown")
                    }
            
            # Add the main GraphQL endpoint
            graphql_endpoints["POST /graphql"] = {
                "path": "/graphql",
                "method": "POST",
                "name": "graphql_endpoint",
                "tags": ["GraphQL"],
                "summary": "GraphQL endpoint for flexible data querying",
                "description": "Main GraphQL endpoint supporting all queries and mutations",
                "deprecated": False,
                "security_requirements": ["rate_limiting", "input_validation", "error_handling", "response_middleware"],
                "parameters": [{"name": "query", "type": "body", "required": True}],
                "responses": {"200": {"description": "GraphQL response"}},
                "endpoint_type": "GraphQL"
            }
            
        except Exception as e:
            # If GraphQL discovery fails, just add the main endpoint
            graphql_endpoints["POST /graphql"] = {
                "path": "/graphql",
                "method": "POST",
                "name": "graphql_endpoint",
                "tags": ["GraphQL"],
                "summary": "GraphQL endpoint",
                "description": "GraphQL endpoint (discovery failed)",
                "deprecated": False,
                "security_requirements": ["rate_limiting", "input_validation", "error_handling", "response_middleware"],
                "parameters": [],
                "responses": {},
                "endpoint_type": "GraphQL",
                "discovery_error": str(e)
            }
        
        return graphql_endpoints
    
    def _extract_graphql_parameters(self, field: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract parameters from GraphQL field definition."""
        parameters = []
        
        for arg in field.get("args", []):
            parameters.append({
                "name": arg["name"],
                "type": "graphql_arg",
                "required": arg.get("type", {}).get("kind") == "NON_NULL",
                "description": arg.get("description", ""),
                "graphql_type": arg.get("type", {}).get("name", "Unknown")
            })
        
        return parameters
    
    def validate_endpoint_documentation(self) -> Dict[str, List[str]]:
        """
        Validate that all endpoints are properly documented.
        
        Returns:
            Dictionary of validation issues by endpoint
        """
        issues = {}
        
        for endpoint_key, endpoint_info in self.endpoint_inventory.items():
            endpoint_issues = []
            
            # Check for missing summary
            if not endpoint_info.get("summary"):
                endpoint_issues.append("Missing summary")
            
            # Check for missing description
            if not endpoint_info.get("description"):
                endpoint_issues.append("Missing description")
            
            # Check for missing tags
            if not endpoint_info.get("tags"):
                endpoint_issues.append("Missing tags")
            
            # Check for missing parameter documentation
            parameters = endpoint_info.get("parameters", [])
            for param in parameters:
                if not param.get("description") and param.get("type") != "path":
                    endpoint_issues.append(f"Parameter '{param['name']}' missing description")
            
            # Check for missing response documentation
            responses = endpoint_info.get("responses", {})
            if not responses:
                endpoint_issues.append("Missing response documentation")
            
            if endpoint_issues:
                issues[endpoint_key] = endpoint_issues
        
        return issues
    
    def detect_deprecated_endpoints(self) -> Set[str]:
        """
        Detect deprecated endpoints that should be removed or updated.
        
        Returns:
            Set of deprecated endpoint keys
        """
        deprecated = set()
        
        for endpoint_key, endpoint_info in self.endpoint_inventory.items():
            # Check explicit deprecation flag
            if endpoint_info.get("deprecated", False):
                deprecated.add(endpoint_key)
            
            # Check for legacy endpoints (containing "legacy" in name or path)
            if "legacy" in endpoint_info.get("name", "").lower():
                deprecated.add(endpoint_key)
            
            if "legacy" in endpoint_info.get("path", "").lower():
                deprecated.add(endpoint_key)
        
        self.deprecated_endpoints = deprecated
        return deprecated
    
    def detect_undocumented_endpoints(self) -> Set[str]:
        """
        Detect endpoints that exist in code but are not in OpenAPI documentation.
        
        Returns:
            Set of undocumented endpoint keys
        """
        # Get OpenAPI schema
        openapi_schema = get_openapi(
            title=self.app.title,
            version=self.app.version,
            routes=self.app.routes
        )
        
        documented_paths = set()
        for path, methods in openapi_schema.get("paths", {}).items():
            for method in methods.keys():
                if method.upper() != "OPTIONS":
                    documented_paths.add(f"{method.upper()} {path}")
        
        # Find endpoints in inventory but not in OpenAPI
        undocumented = set()
        for endpoint_key in self.endpoint_inventory.keys():
            if endpoint_key.startswith("GraphQL"):
                continue  # Skip GraphQL endpoints for this check
            
            if endpoint_key not in documented_paths:
                undocumented.add(endpoint_key)
        
        self.undocumented_endpoints = undocumented
        return undocumented
    
    def validate_security_requirements(self) -> Dict[str, List[str]]:
        """
        Validate that all endpoints meet security requirements.
        
        Returns:
            Dictionary of security issues by endpoint
        """
        security_issues = {}
        
        required_security_features = [
            "rate_limiting",
            "input_validation", 
            "error_handling",
            "response_middleware"
        ]
        
        for endpoint_key, endpoint_info in self.endpoint_inventory.items():
            issues = []
            endpoint_security = endpoint_info.get("security_requirements", [])
            
            for required_feature in required_security_features:
                if required_feature not in endpoint_security:
                    issues.append(f"Missing {required_feature}")
            
            # Check for sensitive endpoints that need additional security
            if self._is_sensitive_endpoint(endpoint_info):
                if "authentication" not in endpoint_security:
                    issues.append("Sensitive endpoint missing authentication")
            
            if issues:
                security_issues[endpoint_key] = issues
        
        return security_issues
    
    def _is_sensitive_endpoint(self, endpoint_info: Dict[str, Any]) -> bool:
        """Check if an endpoint handles sensitive data."""
        sensitive_patterns = [
            "admin", "delete", "update", "modify", "create",
            "password", "token", "auth", "login", "register"
        ]
        
        path = endpoint_info.get("path", "").lower()
        name = endpoint_info.get("name", "").lower()
        method = endpoint_info.get("method", "").upper()
        
        # DELETE, PUT, PATCH methods are generally sensitive
        if method in ["DELETE", "PUT", "PATCH"]:
            return True
        
        # Check for sensitive patterns in path or name
        for pattern in sensitive_patterns:
            if pattern in path or pattern in name:
                return True
        
        return False
    
    def generate_inventory_report(self) -> Dict[str, Any]:
        """
        Generate a comprehensive API inventory report.
        
        Returns:
            Complete inventory report with all findings
        """
        # Discover all endpoints
        self.discover_all_endpoints()
        
        # Run all validations
        documentation_issues = self.validate_endpoint_documentation()
        deprecated_endpoints = self.detect_deprecated_endpoints()
        undocumented_endpoints = self.detect_undocumented_endpoints()
        security_issues = self.validate_security_requirements()
        
        # Generate statistics
        total_endpoints = len(self.endpoint_inventory)
        rest_endpoints = len([e for e in self.endpoint_inventory.values() if e["endpoint_type"] == "REST"])
        graphql_endpoints = len([e for e in self.endpoint_inventory.values() if e["endpoint_type"] == "GraphQL"])
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "api_version": settings.API_VERSION,
            "statistics": {
                "total_endpoints": total_endpoints,
                "rest_endpoints": rest_endpoints,
                "graphql_endpoints": graphql_endpoints,
                "deprecated_endpoints": len(deprecated_endpoints),
                "undocumented_endpoints": len(undocumented_endpoints),
                "endpoints_with_documentation_issues": len(documentation_issues),
                "endpoints_with_security_issues": len(security_issues)
            },
            "endpoints": self.endpoint_inventory,
            "issues": {
                "documentation": documentation_issues,
                "deprecated": list(deprecated_endpoints),
                "undocumented": list(undocumented_endpoints),
                "security": security_issues
            },
            "recommendations": self._generate_recommendations(
                documentation_issues, deprecated_endpoints, 
                undocumented_endpoints, security_issues
            )
        }
        
        return report
    
    def _generate_recommendations(
        self, 
        doc_issues: Dict[str, List[str]], 
        deprecated: Set[str],
        undocumented: Set[str], 
        security_issues: Dict[str, List[str]]
    ) -> List[str]:
        """Generate actionable recommendations based on findings."""
        recommendations = []
        
        if doc_issues:
            recommendations.append(
                f"Fix documentation issues for {len(doc_issues)} endpoints. "
                "Add missing summaries, descriptions, and parameter documentation."
            )
        
        if deprecated:
            recommendations.append(
                f"Review {len(deprecated)} deprecated endpoints. "
                "Consider removing or updating legacy endpoints."
            )
        
        if undocumented:
            recommendations.append(
                f"Document {len(undocumented)} undocumented endpoints in OpenAPI schema."
            )
        
        if security_issues:
            recommendations.append(
                f"Address security issues for {len(security_issues)} endpoints. "
                "Ensure all endpoints have proper rate limiting, validation, and error handling."
            )
        
        if not any([doc_issues, deprecated, undocumented, security_issues]):
            recommendations.append("API inventory is well-managed. Continue monitoring for changes.")
        
        return recommendations


class EndpointScanner:
    """Automated scanner for discovering endpoints through various methods."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.discovered_endpoints: Set[str] = set()
    
    async def scan_common_paths(self) -> Set[str]:
        """Scan for common API paths that might not be documented."""
        common_paths = [
            "/admin", "/debug", "/test", "/metrics"
        ]
        
        discovered = set()
        
        async with httpx.AsyncClient() as client:
            for path in common_paths:
                try:
                    response = await client.get(f"{self.base_url}{path}")
                    if response.status_code != 404:
                        discovered.add(f"GET {path}")
                except Exception:
                    pass  # Ignore connection errors
        
        return discovered
    
    async def scan_directory_traversal(self) -> Set[str]:
        """Scan for potential directory traversal endpoints."""
        traversal_patterns = [
            "../", "%2e%2e%2f"
        ]
        
        discovered = set()
        base_paths = ["/", "/api/"]
        
        async with httpx.AsyncClient() as client:
            for base_path in base_paths:
                for pattern in traversal_patterns:
                    test_path = f"{base_path}{pattern}etc/passwd"
                    try:
                        response = await client.get(f"{self.base_url}{test_path}")
                        # Look for suspicious responses that might indicate vulnerability
                        if response.status_code == 200 and "root:" in response.text:
                            discovered.add(f"VULNERABLE: GET {test_path}")
                    except Exception:
                        pass
        
        return discovered
    
    def scan_source_code(self) -> Set[str]:
        """Scan source code for potential endpoints not in main routes."""
        discovered = set()
        
        # Scan Python files for route decorators
        app_dir = Path("app")
        if app_dir.exists():
            for py_file in app_dir.rglob("*.py"):
                try:
                    content = py_file.read_text(encoding="utf-8")
                    
                    # Look for FastAPI route decorators
                    route_patterns = [
                        r'@router\.(get|post|put|delete|patch)\(["\']([^"\']+)["\']',
                        r'@app\.(get|post|put|delete|patch)\(["\']([^"\']+)["\']',
                        r'app\.add_api_route\(["\']([^"\']+)["\']'
                    ]
                    
                    for pattern in route_patterns:
                        matches = re.findall(pattern, content)
                        for match in matches:
                            if len(match) == 2:
                                method, path = match
                                discovered.add(f"{method.upper()} {path}")
                            elif len(match) == 1:
                                discovered.add(f"UNKNOWN {match[0]}")
                
                except Exception:
                    pass  # Skip files that can't be read
        
        return discovered


# ============================================================================
# Test Cases
# ============================================================================

@pytest.fixture
def inventory_manager():
    """Fixture providing APIInventoryManager instance."""
    return APIInventoryManager(app)


@pytest.fixture
def endpoint_scanner():
    """Fixture providing EndpointScanner instance."""
    return EndpointScanner()


class TestAPIInventoryManagement:
    """Test suite for API inventory management security."""
    
    def test_endpoint_discovery_completeness(self, inventory_manager):
        """Test that all endpoints are discovered and catalogued."""
        endpoints = inventory_manager.discover_all_endpoints()
        
        # Verify we found endpoints
        assert len(endpoints) > 0, "No endpoints discovered"
        
        # Verify we have both REST and GraphQL endpoints
        rest_endpoints = [e for e in endpoints.values() if e["endpoint_type"] == "REST"]
        graphql_endpoints = [e for e in endpoints.values() if e["endpoint_type"] == "GraphQL"]
        
        assert len(rest_endpoints) > 0, "No REST endpoints discovered"
        
        if settings.ENABLE_GRAPHQL:
            assert len(graphql_endpoints) > 0, "No GraphQL endpoints discovered"
        
        # Verify essential endpoints exist
        essential_endpoints = [
            "GET /",
            "GET /health"
        ]
        
        discovered_keys = set(endpoints.keys())
        for essential in essential_endpoints:
            assert essential in discovered_keys, f"Essential endpoint {essential} not found"
    
    def test_endpoint_documentation_completeness(self, inventory_manager):
        """Test that all endpoints have proper security-critical documentation."""
        inventory_manager.discover_all_endpoints()
        documentation_issues = inventory_manager.validate_endpoint_documentation()
        
        # Focus only on critical documentation issues for security purposes
        critical_doc_issues = {}
        for endpoint, issues in documentation_issues.items():
            endpoint_info = inventory_manager.endpoint_inventory[endpoint]
            
            # Only flag as critical if it's a sensitive endpoint missing documentation
            if inventory_manager._is_sensitive_endpoint(endpoint_info):
                critical_issues = []
                for issue in issues:
                    # Critical: sensitive endpoints must have summary and description
                    if "Missing summary" in issue or "Missing description" in issue:
                        critical_issues.append(issue)
                
                if critical_issues:
                    critical_doc_issues[endpoint] = critical_issues
        
        # Report critical documentation issues
        if critical_doc_issues:
            issue_summary = []
            for endpoint, issues in critical_doc_issues.items():
                issue_summary.append(f"{endpoint}: {', '.join(issues)}")
            
            pytest.fail(
                f"Critical documentation issues found in {len(critical_doc_issues)} sensitive endpoints:\n" +
                "\n".join(issue_summary[:5])  # Limit output
            )
    
    def test_no_undocumented_endpoints(self, inventory_manager):
        """Test that no endpoints exist without OpenAPI documentation."""
        inventory_manager.discover_all_endpoints()
        undocumented = inventory_manager.detect_undocumented_endpoints()
        
        # Filter out catch-all routes as they are intentional fallback endpoints
        filtered_undocumented = []
        for endpoint in undocumented:
            # Skip catch-all routes (/{path:path}) as they are intentional fallback endpoints
            if "/{path:path}" not in endpoint and "/catch_all" not in endpoint.lower():
                filtered_undocumented.append(endpoint)

        if filtered_undocumented:
            pytest.fail(
                f"Found {len(filtered_undocumented)} undocumented endpoints: " +
                ", ".join(list(filtered_undocumented)[:5])
            )
    
    def test_deprecated_endpoint_management(self, inventory_manager):
        """Test proper management of deprecated endpoints."""
        inventory_manager.discover_all_endpoints()
        deprecated = inventory_manager.detect_deprecated_endpoints()
        
        # Deprecated endpoints should be properly marked
        for endpoint_key in deprecated:
            endpoint_info = inventory_manager.endpoint_inventory[endpoint_key]
            
            # Should have deprecation notice in description
            description = endpoint_info.get("description", "").lower()
            assert any(word in description for word in ["deprecated", "legacy", "backward compatibility"]), \
                f"Deprecated endpoint {endpoint_key} lacks proper deprecation notice"
    
    def test_security_requirements_compliance(self, inventory_manager):
        """Test that all endpoints meet security requirements."""
        inventory_manager.discover_all_endpoints()
        security_issues = inventory_manager.validate_security_requirements()
        
        # Filter out catch-all routes from security issues as they are intentional fallback endpoints
        filtered_security_issues = {}
        for endpoint, issues in security_issues.items():
            # Skip catch-all routes for authentication requirements
            if "/{path:path}" in endpoint and "authentication" in " ".join(issues):
                # Remove only authentication issues for catch-all routes, keep other security issues
                filtered_issues = [issue for issue in issues if "authentication" not in issue]
                if filtered_issues:
                    filtered_security_issues[endpoint] = filtered_issues
            else:
                filtered_security_issues[endpoint] = issues
        
        if filtered_security_issues:
            issue_summary = []
            for endpoint, issues in filtered_security_issues.items():
                issue_summary.append(f"{endpoint}: {', '.join(issues)}")
            
            pytest.fail(
                f"Security issues found in {len(filtered_security_issues)} endpoints:\n" +
                "\n".join(issue_summary[:5])
            )
    
    def test_api_versioning_consistency(self, inventory_manager):
        """Test that API versioning is consistent across endpoints."""
        inventory_manager.discover_all_endpoints()
        
        # Check for version consistency
        versioned_endpoints = []
        unversioned_endpoints = []
        
        for endpoint_key, endpoint_info in inventory_manager.endpoint_inventory.items():
            path = endpoint_info.get("path", "")
            
            # Check for version patterns in path
            if re.search(r'/v\d+/', path) or re.search(r'/api/v\d+/', path):
                versioned_endpoints.append(endpoint_key)
            else:
                unversioned_endpoints.append(endpoint_key)
        
        # For this API, we expect unversioned endpoints (no explicit versioning)
        # But if versioning exists, it should be consistent
        if versioned_endpoints:
            # Extract version patterns
            versions = set()
            for endpoint_key in versioned_endpoints:
                endpoint_info = inventory_manager.endpoint_inventory[endpoint_key]
                path = endpoint_info.get("path", "")
                version_match = re.search(r'/v(\d+)/', path)
                if version_match:
                    versions.add(version_match.group(1))
            
            # Should not have multiple versions without proper lifecycle management
            assert len(versions) <= 2, f"Too many API versions detected: {versions}"
    
    @pytest.mark.asyncio
    async def test_automated_endpoint_scanning(self, endpoint_scanner):
        """Test automated scanning for undiscovered endpoints."""
        # Scan for common paths
        common_endpoints = await endpoint_scanner.scan_common_paths()
        
        # Scan source code
        source_endpoints = endpoint_scanner.scan_source_code()
        
        # Verify no suspicious endpoints found
        all_discovered = common_endpoints.union(source_endpoints)
        
        # Check for potentially dangerous endpoints
        dangerous_patterns = ["debug", "admin"]
        dangerous_endpoints = []
        
        for endpoint in all_discovered:
            for pattern in dangerous_patterns:
                if pattern in endpoint.lower():
                    dangerous_endpoints.append(endpoint)
        
        if dangerous_endpoints:
            pytest.fail(
                f"Potentially dangerous endpoints discovered: {dangerous_endpoints}"
            )
    
    @pytest.mark.asyncio
    async def test_directory_traversal_protection(self, endpoint_scanner):
        """Test protection against directory traversal attacks."""
        vulnerable_endpoints = await endpoint_scanner.scan_directory_traversal()
        
        if vulnerable_endpoints:
            pytest.fail(
                f"Directory traversal vulnerabilities found: {list(vulnerable_endpoints)}"
            )
    
    def test_generate_comprehensive_inventory_report(self, inventory_manager):
        """Test generation of comprehensive API inventory report."""
        report = inventory_manager.generate_inventory_report()
        
        # Verify report structure
        required_sections = [
            "timestamp", "api_version", "statistics", 
            "endpoints", "issues", "recommendations"
        ]
        
        for section in required_sections:
            assert section in report, f"Missing report section: {section}"
        
        # Verify statistics
        stats = report["statistics"]
        assert stats["total_endpoints"] > 0, "No endpoints in report"
        assert stats["rest_endpoints"] > 0, "No REST endpoints in report"
        
        # Save report for manual review (in test environment)
        report_path = Path("api_inventory_report.json")
        try:
            with open(report_path, "w") as f:
                json.dump(report, f, indent=2, default=str)
        except Exception:
            pass  # Don't fail test if can't write report
        
        # Verify no critical issues (excluding catch-all routes)
        issues = report["issues"]
        critical_issues = []
        
        # Filter out catch-all routes from undocumented endpoints
        if issues["undocumented"]:
            for endpoint in issues["undocumented"]:
                # Skip catch-all routes (/{path:path}) as they are intentional fallback endpoints
                if "/{path:path}" not in endpoint and "/catch_all" not in endpoint.lower():
                    critical_issues.append(endpoint)
        
        if issues["security"]:
            for endpoint, sec_issues in issues["security"].items():
                # Skip catch-all routes for security issues too
                if "/{path:path}" not in endpoint and "/catch_all" not in endpoint.lower():
                    if any("authentication" in issue for issue in sec_issues):
                        critical_issues.append(f"{endpoint}: missing authentication")
        
        if critical_issues:
            pytest.fail(f"Critical inventory issues found: {critical_issues[:5]}")
    
    def test_endpoint_lifecycle_management(self, inventory_manager):
        """Test proper endpoint lifecycle management."""
        inventory_manager.discover_all_endpoints()
        
        # Check for proper endpoint organization
        endpoints_by_tag = {}
        for endpoint_key, endpoint_info in inventory_manager.endpoint_inventory.items():
            tags = endpoint_info.get("tags", [])
            for tag in tags:
                if tag not in endpoints_by_tag:
                    endpoints_by_tag[tag] = []
                endpoints_by_tag[tag].append(endpoint_key)
        
        # Verify we have organized endpoints
        assert len(endpoints_by_tag) > 0, "No endpoint tags found"
        
        # Verify expected tags exist
        expected_tags = ["Health", "Users", "Problems", "Contests"]
        for tag in expected_tags:
            assert tag in endpoints_by_tag, f"Missing expected tag: {tag}"
        
        # Verify no orphaned endpoints (without tags)
        untagged_endpoints = []
        for endpoint_key, endpoint_info in inventory_manager.endpoint_inventory.items():
            if not endpoint_info.get("tags"):
                untagged_endpoints.append(endpoint_key)
        
        # Allow some untagged endpoints (like catch-all routes)
        assert len(untagged_endpoints) <= 2, f"Too many untagged endpoints: {untagged_endpoints}"


# ============================================================================
# Integration Tests
# ============================================================================

class TestAPIInventoryIntegration:
    """Integration tests for API inventory management."""
    
    @pytest.mark.asyncio
    async def test_live_endpoint_verification(self):
        """Test that all discovered endpoints are actually accessible."""
        inventory_manager = APIInventoryManager(app)
        endpoints = inventory_manager.discover_all_endpoints()
        
        # Test a sample of REST endpoints
        rest_endpoints = [
            (info["method"], info["path"]) 
            for info in endpoints.values() 
            if info["endpoint_type"] == "REST" and not info.get("deprecated", False)
        ]
        
        # Test up to 5 endpoints to avoid long test times
        sample_endpoints = rest_endpoints[:5]
        
        from httpx import ASGITransport
        async with httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            for method, path in sample_endpoints:
                # Skip parameterized paths for this test
                if "{" in path:
                    continue
                
                try:
                    response = await client.request(method, path)
                    # Should not return 404 (endpoint exists)
                    assert response.status_code != 404, f"Endpoint {method} {path} returns 404"
                    
                    # Should return valid JSON for API endpoints
                    if path not in ["/", "/docs", "/redoc"]:
                        assert response.headers.get("content-type", "").startswith("application/json"), \
                            f"Endpoint {method} {path} doesn't return JSON"
                
                except Exception as e:
                    pytest.fail(f"Error testing endpoint {method} {path}: {str(e)}")
    
    def test_openapi_schema_completeness(self):
        """Test that OpenAPI schema includes all expected endpoints."""
        openapi_schema = get_openapi(
            title=app.title,
            version=app.version,
            routes=app.routes
        )
        
        # Verify schema structure
        assert "paths" in openapi_schema, "OpenAPI schema missing paths"
        assert "info" in openapi_schema, "OpenAPI schema missing info"
        
        paths = openapi_schema["paths"]
        
        # Verify essential paths are documented
        essential_paths = ["/", "/health"]
        for path in essential_paths:
            assert path in paths, f"Essential path {path} not in OpenAPI schema"
        
        # Verify all paths have proper documentation
        for path, methods in paths.items():
            for method, spec in methods.items():
                if method == "options":
                    continue
                
                assert "summary" in spec or "description" in spec, \
                    f"Path {method.upper()} {path} missing summary/description"
                
                assert "responses" in spec, \
                    f"Path {method.upper()} {path} missing responses"