"""
LeetCode GraphQL client for communicating with LeetCode's GraphQL API.
"""

import asyncio
import logging
import time
from typing import Any, Dict, Optional

import httpx

from app.core.settings import settings
from app.models.exceptions import LeetCodeAPIError
from app.security.api_consumption_monitor import api_monitor

logger = logging.getLogger(__name__)


class LeetCodeGraphQLClient:
    """
    Async HTTP client for LeetCode GraphQL API with retry logic and error handling.
    
    This client handles communication with LeetCode's GraphQL endpoint, including
    proper headers, timeout handling, and retry logic for network resilience.
    """

    def __init__(self):
        """Initialize the LeetCode GraphQL client."""
        self.base_url = settings.LEETCODE_GRAPHQL_URL
        self.headers = {
            "Content-Type": "application/json",
            "Referer": settings.LEETCODE_REFERER,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        }
        self.timeout = 30.0
        self.max_retries = 3
        self.retry_delay = 1.0  # Initial delay in seconds

    async def execute_query(
        self, 
        query: str, 
        variables: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute a GraphQL query against LeetCode's API.
        
        Args:
            query: The GraphQL query string
            variables: Optional variables for the query
            
        Returns:
            Dict containing the GraphQL response data
            
        Raises:
            LeetCodeAPIError: If the request fails or returns errors
        """
        start_time = time.time()
        success = False
        error_type = None
        
        try:
            # Security validation of request data
            if not api_monitor.validate_request_data(query, variables):
                raise LeetCodeAPIError("Request blocked by security validation")
            
            # Check rate limiting
            if not api_monitor.check_rate_limiting():
                raise LeetCodeAPIError("Rate limit exceeded")
            
            payload = {
                "query": query,
                "variables": variables or {}
            }
            
            for attempt in range(self.max_retries + 1):
                try:
                    async with httpx.AsyncClient() as client:
                        logger.debug(
                            f"Executing GraphQL query (attempt {attempt + 1}/{self.max_retries + 1})"
                        )
                        
                        response = await client.post(
                            self.base_url,
                            json=payload,
                            headers=self.headers,
                            timeout=self.timeout
                        )
                        
                        # Check HTTP status
                        response.raise_for_status()
                        
                        # Parse JSON response
                        try:
                            result = response.json()
                        except ValueError as e:
                            error_type = "json_parse_error"
                            raise LeetCodeAPIError(f"Invalid JSON response: {str(e)}")
                        
                        # Security validation of response data
                        response_size = len(response.content)
                        if not api_monitor.validate_response_data(result, response_size):
                            error_type = "response_security_validation"
                            raise LeetCodeAPIError("Response blocked by security validation")
                        
                        # Check for GraphQL errors
                        if "errors" in result:
                            error_messages = [error.get("message", "Unknown error") 
                                            for error in result["errors"]]
                            error_type = "graphql_error"
                            # Sanitize error messages to prevent information disclosure
                            sanitized_messages = [
                                api_monitor.sanitize_error_message(msg) for msg in error_messages
                            ]
                            raise LeetCodeAPIError(f"GraphQL errors: {', '.join(sanitized_messages)}")
                        
                        # Return the data portion of the response
                        data = result.get("data")
                        if data is None:
                            error_type = "no_data"
                            raise LeetCodeAPIError("No data in GraphQL response")
                        
                        logger.debug("GraphQL query executed successfully")
                        success = True
                        return data
                        
                except httpx.TimeoutException:
                    error_type = "timeout"
                    error_msg = f"Request timeout after {self.timeout} seconds"
                    if attempt < self.max_retries:
                        logger.warning(f"{error_msg}, retrying in {self.retry_delay} seconds...")
                        await asyncio.sleep(self.retry_delay)
                        self.retry_delay *= 2  # Exponential backoff
                        continue
                    else:
                        raise LeetCodeAPIError(error_msg)
                        
                except httpx.RequestError as e:
                    error_type = "network_error"
                    error_msg = f"Network error: {str(e)}"
                    if attempt < self.max_retries:
                        logger.warning(f"{error_msg}, retrying in {self.retry_delay} seconds...")
                        await asyncio.sleep(self.retry_delay)
                        self.retry_delay *= 2  # Exponential backoff
                        continue
                    else:
                        raise LeetCodeAPIError(error_msg)
                        
                except httpx.HTTPStatusError as e:
                    error_type = f"http_{e.response.status_code}"
                    # Don't retry on client errors (4xx), only on server errors (5xx)
                    if e.response.status_code >= 500 and attempt < self.max_retries:
                        logger.warning(
                            f"HTTP {e.response.status_code} error, retrying in {self.retry_delay} seconds..."
                        )
                        await asyncio.sleep(self.retry_delay)
                        self.retry_delay *= 2  # Exponential backoff
                        continue
                    else:
                        # Sanitize HTTP error response to prevent information disclosure
                        sanitized_response = api_monitor.sanitize_error_message(e.response.text)
                        raise LeetCodeAPIError(
                            f"HTTP error {e.response.status_code}: {sanitized_response}"
                        )
                
                except Exception as e:
                    error_type = "unexpected_error"
                    # For any other unexpected errors, don't retry
                    raise LeetCodeAPIError(f"Unexpected error: {str(e)}")
            
            # This should never be reached due to the loop structure, but just in case
            error_type = "max_retries_exceeded"
            raise LeetCodeAPIError("Maximum retry attempts exceeded")
            
        finally:
            # Monitor request metrics for security analysis
            response_time = time.time() - start_time
            api_monitor.monitor_request_metrics(success, response_time, error_type)

    async def health_check(self) -> bool:
        """
        Perform a simple health check against the LeetCode API.
        
        Returns:
            True if the API is accessible, False otherwise
        """
        try:
            # Simple introspection query to check if the API is accessible
            health_query = """
            query {
                __schema {
                    queryType {
                        name
                    }
                }
            }
            """
            await self.execute_query(health_query)
            return True
        except LeetCodeAPIError:
            return False