"""
Rate limiting middleware for FastAPI application with IP-based limiting and sliding window.
"""

import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Tuple

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.settings import settings
from app.middleware.response_middleware import ResponseMiddleware

# Configure logger
logger = logging.getLogger(__name__)


class RateLimitEntry:
    """Represents a rate limit entry for an IP address."""
    
    def __init__(self, window_seconds: int):
        """
        Initialize rate limit entry.
        
        Args:
            window_seconds: Size of the sliding window in seconds
        """
        self.window_seconds = window_seconds
        self.requests: List[datetime] = []
    
    def add_request(self, timestamp: Optional[datetime] = None) -> None:
        """
        Add a request timestamp.
        
        Args:
            timestamp: Request timestamp (uses current time if None)
        """
        if timestamp is None:
            timestamp = datetime.now(timezone.utc)
        
        self.requests.append(timestamp)
        self._cleanup_old_requests(timestamp)
    
    def get_request_count(self, timestamp: Optional[datetime] = None) -> int:
        """
        Get the number of requests in the current window.
        
        Args:
            timestamp: Current timestamp (uses current time if None)
            
        Returns:
            Number of requests in the sliding window
        """
        if timestamp is None:
            timestamp = datetime.now(timezone.utc)
        
        self._cleanup_old_requests(timestamp)
        return len(self.requests)
    
    def is_rate_limited(self, limit: int, timestamp: Optional[datetime] = None) -> bool:
        """
        Check if the rate limit has been exceeded.
        
        Args:
            limit: Maximum number of requests allowed
            timestamp: Current timestamp (uses current time if None)
            
        Returns:
            True if rate limit is exceeded
        """
        return self.get_request_count(timestamp) >= limit
    
    def get_reset_time(self, timestamp: Optional[datetime] = None) -> datetime:
        """
        Get the time when the rate limit will reset.
        
        Args:
            timestamp: Current timestamp (uses current time if None)
            
        Returns:
            Timestamp when the oldest request will expire
        """
        if timestamp is None:
            timestamp = datetime.now(timezone.utc)
        
        self._cleanup_old_requests(timestamp)
        
        if not self.requests:
            return timestamp
        
        # The reset time is when the oldest request expires
        oldest_request = min(self.requests)
        return oldest_request + timedelta(seconds=self.window_seconds)
    
    def _cleanup_old_requests(self, current_time: datetime) -> None:
        """
        Remove requests that are outside the sliding window.
        
        Args:
            current_time: Current timestamp
        """
        cutoff_time = current_time - timedelta(seconds=self.window_seconds)
        self.requests = [req for req in self.requests if req > cutoff_time]


class RateLimitStorage:
    """In-memory storage for rate limiting data."""
    
    def __init__(self):
        """Initialize the rate limit storage."""
        self._entries: Dict[str, RateLimitEntry] = {}
        self._stats = {
            "total_requests": 0,
            "blocked_requests": 0,
            "unique_ips": 0
        }
    
    def get_entry(self, ip_address: str) -> RateLimitEntry:
        """
        Get or create a rate limit entry for an IP address.
        
        Args:
            ip_address: The IP address
            
        Returns:
            RateLimitEntry for the IP address
        """
        if ip_address not in self._entries:
            self._entries[ip_address] = RateLimitEntry(settings.RATE_LIMIT_WINDOW)
            self._stats["unique_ips"] = len(self._entries)
        
        return self._entries[ip_address]
    
    def record_request(self, ip_address: str) -> None:
        """
        Record a request for an IP address.
        
        Args:
            ip_address: The IP address making the request
        """
        entry = self.get_entry(ip_address)
        entry.add_request()
        self._stats["total_requests"] += 1
    
    def record_blocked_request(self) -> None:
        """Record a blocked request for statistics."""
        self._stats["blocked_requests"] += 1
    
    def is_rate_limited(self, ip_address: str) -> bool:
        """
        Check if an IP address is rate limited.
        
        Args:
            ip_address: The IP address to check
            
        Returns:
            True if the IP is rate limited
        """
        entry = self.get_entry(ip_address)
        return entry.is_rate_limited(settings.RATE_LIMIT_REQUESTS)
    
    def get_rate_limit_info(self, ip_address: str) -> Dict[str, any]:
        """
        Get rate limit information for an IP address.
        
        Args:
            ip_address: The IP address
            
        Returns:
            Dictionary with rate limit information
        """
        entry = self.get_entry(ip_address)
        current_time = datetime.now(timezone.utc)
        
        request_count = entry.get_request_count(current_time)
        reset_time = entry.get_reset_time(current_time)
        remaining = max(0, settings.RATE_LIMIT_REQUESTS - request_count)
        
        return {
            "limit": settings.RATE_LIMIT_REQUESTS,
            "remaining": remaining,
            "reset_time": reset_time,
            "window_seconds": settings.RATE_LIMIT_WINDOW,
            "current_count": request_count
        }
    
    def cleanup_expired_entries(self) -> int:
        """
        Remove entries that have no requests in the current window.
        
        Returns:
            Number of entries removed
        """
        current_time = datetime.now(timezone.utc)
        expired_ips = []
        
        for ip_address, entry in self._entries.items():
            if entry.get_request_count(current_time) == 0:
                expired_ips.append(ip_address)
        
        for ip_address in expired_ips:
            del self._entries[ip_address]
        
        if expired_ips:
            self._stats["unique_ips"] = len(self._entries)
            logger.debug(f"Cleaned up {len(expired_ips)} expired rate limit entries")
        
        return len(expired_ips)
    
    def get_stats(self) -> Dict[str, any]:
        """Get rate limiting statistics."""
        total_requests = self._stats["total_requests"]
        blocked_requests = self._stats["blocked_requests"]
        block_rate = (blocked_requests / total_requests * 100) if total_requests > 0 else 0
        
        return {
            "total_requests": total_requests,
            "blocked_requests": blocked_requests,
            "unique_ips": self._stats["unique_ips"],
            "active_entries": len(self._entries),
            "block_rate_percent": round(block_rate, 2)
        }
    
    def clear(self) -> None:
        """Clear all rate limit entries."""
        count = len(self._entries)
        self._entries.clear()
        self._stats = {
            "total_requests": 0,
            "blocked_requests": 0,
            "unique_ips": 0
        }
        logger.info(f"Rate limit storage cleared: {count} entries removed")


# Global rate limit storage instance
_rate_limit_storage = RateLimitStorage()


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware that enforces IP-based rate limits with sliding window.
    """
    
    def __init__(self, app, storage: Optional[RateLimitStorage] = None):
        """
        Initialize rate limit middleware.
        
        Args:
            app: FastAPI application
            storage: Rate limit storage instance (uses global instance if None)
        """
        super().__init__(app)
        self.storage = storage or _rate_limit_storage
        self.enabled = settings.ENABLE_RATE_LIMITING
    
    async def dispatch(self, request: Request, call_next) -> Response:
        """
        Process request with rate limiting logic.
        
        Args:
            request: The incoming HTTP request
            call_next: The next middleware or endpoint handler
            
        Returns:
            Response: HTTP response or rate limit error
        """
        # Skip rate limiting if disabled
        if not self.enabled:
            return await call_next(request)
        
        # Skip rate limiting for certain endpoints
        if self._should_skip_rate_limiting(request):
            return await call_next(request)
        
        # Get client IP address
        client_ip = self._get_client_ip(request)
        
        # Check if rate limited
        if self.storage.is_rate_limited(client_ip):
            self.storage.record_blocked_request()
            logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            return self._create_rate_limit_response(client_ip)
        
        # Record the request
        self.storage.record_request(client_ip)
        
        # Process the request
        response = await call_next(request)
        
        # Add rate limit headers to response
        self._add_rate_limit_headers(response, client_ip)
        
        return response
    
    def _should_skip_rate_limiting(self, request: Request) -> bool:
        """
        Determine if rate limiting should be skipped for this request.
        
        Args:
            request: The HTTP request
            
        Returns:
            True if rate limiting should be skipped
        """
        # Skip rate limiting for health checks and documentation
        skip_paths = ["/health", "/docs", "/redoc", "/openapi.json"]
        
        return any(request.url.path.startswith(path) for path in skip_paths)
    
    def _get_client_ip(self, request: Request) -> str:
        """
        Extract client IP address from request.
        
        Args:
            request: The HTTP request
            
        Returns:
            Client IP address
        """
        # Check for forwarded headers (for proxy/load balancer scenarios)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            # Take the first IP in the chain
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip.strip()
        
        # Fall back to direct client IP
        if request.client:
            return request.client.host
        
        # Default fallback
        return "unknown"
    
    def _create_rate_limit_response(self, client_ip: str) -> Response:
        """
        Create a rate limit exceeded response.
        
        Args:
            client_ip: The client IP address
            
        Returns:
            HTTP 429 response
        """
        rate_limit_info = self.storage.get_rate_limit_info(client_ip)
        
        # Calculate retry-after in seconds
        reset_time = rate_limit_info["reset_time"]
        current_time = datetime.now(timezone.utc)
        retry_after = max(1, int((reset_time - current_time).total_seconds()))
        
        response = ResponseMiddleware.error_response(
            error_key="RATE_LIMIT_EXCEEDED",
            details=f"Rate limit: {rate_limit_info['limit']} requests per {rate_limit_info['window_seconds']} seconds",
            status_code=settings.RESPONSE_CODES["RATE_LIMITED"]
        )
        
        # Add rate limit headers
        response.headers["X-RateLimit-Limit"] = str(rate_limit_info["limit"])
        response.headers["X-RateLimit-Remaining"] = "0"
        response.headers["X-RateLimit-Reset"] = str(int(reset_time.timestamp()))
        response.headers["Retry-After"] = str(retry_after)
        
        return response
    
    def _add_rate_limit_headers(self, response: Response, client_ip: str) -> None:
        """
        Add rate limit headers to response.
        
        Args:
            response: The HTTP response
            client_ip: The client IP address
        """
        try:
            rate_limit_info = self.storage.get_rate_limit_info(client_ip)
            
            response.headers["X-RateLimit-Limit"] = str(rate_limit_info["limit"])
            response.headers["X-RateLimit-Remaining"] = str(rate_limit_info["remaining"])
            response.headers["X-RateLimit-Reset"] = str(int(rate_limit_info["reset_time"].timestamp()))
            
        except Exception as e:
            logger.warning(f"Failed to add rate limit headers: {str(e)}")
    
    def get_rate_limit_stats(self) -> Dict[str, any]:
        """Get rate limiting statistics."""
        return self.storage.get_stats()
    
    def clear_rate_limits(self) -> None:
        """Clear all rate limit entries."""
        self.storage.clear()
    
    def cleanup_expired_entries(self) -> int:
        """Clean up expired rate limit entries."""
        return self.storage.cleanup_expired_entries()


def get_rate_limit_storage() -> RateLimitStorage:
    """Get the global rate limit storage instance."""
    return _rate_limit_storage