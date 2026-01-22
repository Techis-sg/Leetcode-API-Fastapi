"""
Cache middleware for FastAPI application with configurable TTL and memory-based storage.
"""

import hashlib
import json
import logging
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, Optional, Tuple

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.core.settings import settings

# Configure logger
logger = logging.getLogger(__name__)


class CacheEntry:
    """Represents a cached response entry with expiration."""
    
    def __init__(self, data: Any, ttl_seconds: int):
        """
        Initialize cache entry.
        
        Args:
            data: The data to cache
            ttl_seconds: Time to live in seconds
        """
        self.data = data
        self.created_at = datetime.now(timezone.utc)
        self.expires_at = self.created_at + timedelta(seconds=ttl_seconds)
    
    def is_expired(self) -> bool:
        """Check if the cache entry has expired."""
        return datetime.now(timezone.utc) > self.expires_at
    
    def get_age_seconds(self) -> float:
        """Get the age of the cache entry in seconds."""
        return (datetime.now(timezone.utc) - self.created_at).total_seconds()


class MemoryCache:
    """In-memory cache implementation with TTL support."""
    
    def __init__(self):
        """Initialize the memory cache."""
        self._cache: Dict[str, CacheEntry] = {}
        self._stats = {
            "hits": 0,
            "misses": 0,
            "sets": 0,
            "evictions": 0
        }
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get a value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value if exists and not expired, None otherwise
        """
        if key not in self._cache:
            self._stats["misses"] += 1
            return None
        
        entry = self._cache[key]
        
        if entry.is_expired():
            # Remove expired entry
            del self._cache[key]
            self._stats["evictions"] += 1
            self._stats["misses"] += 1
            logger.debug(f"Cache entry expired and removed: {key}")
            return None
        
        self._stats["hits"] += 1
        logger.debug(f"Cache hit for key: {key} (age: {entry.get_age_seconds():.1f}s)")
        return entry.data
    
    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
        """
        Set a value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl_seconds: Time to live in seconds (uses default if None)
        """
        ttl = ttl_seconds or settings.CACHE_TTL
        self._cache[key] = CacheEntry(value, ttl)
        self._stats["sets"] += 1
        logger.debug(f"Cache set for key: {key} (TTL: {ttl}s)")
    
    def delete(self, key: str) -> bool:
        """
        Delete a value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if key existed and was deleted, False otherwise
        """
        if key in self._cache:
            del self._cache[key]
            logger.debug(f"Cache entry deleted: {key}")
            return True
        return False
    
    def clear(self) -> None:
        """Clear all cache entries."""
        count = len(self._cache)
        self._cache.clear()
        logger.info(f"Cache cleared: {count} entries removed")
    
    def cleanup_expired(self) -> int:
        """
        Remove all expired entries from cache.
        
        Returns:
            Number of entries removed
        """
        expired_keys = [
            key for key, entry in self._cache.items()
            if entry.is_expired()
        ]
        
        for key in expired_keys:
            del self._cache[key]
        
        if expired_keys:
            self._stats["evictions"] += len(expired_keys)
            logger.debug(f"Cleaned up {len(expired_keys)} expired cache entries")
        
        return len(expired_keys)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_requests = self._stats["hits"] + self._stats["misses"]
        hit_rate = (self._stats["hits"] / total_requests * 100) if total_requests > 0 else 0
        
        return {
            "entries": len(self._cache),
            "hits": self._stats["hits"],
            "misses": self._stats["misses"],
            "sets": self._stats["sets"],
            "evictions": self._stats["evictions"],
            "hit_rate_percent": round(hit_rate, 2)
        }


# Global cache instance
_cache_instance = MemoryCache()


class CacheMiddleware(BaseHTTPMiddleware):
    """
    Cache middleware that caches GET request responses based on URL and query parameters.
    """
    
    def __init__(self, app, cache_instance: Optional[MemoryCache] = None):
        """
        Initialize cache middleware.
        
        Args:
            app: FastAPI application
            cache_instance: Cache instance to use (uses global instance if None)
        """
        super().__init__(app)
        self.cache = cache_instance or _cache_instance
        self.enabled = settings.ENABLE_CACHING
    
    async def dispatch(self, request: Request, call_next) -> Response:
        """
        Process request with caching logic.
        
        Args:
            request: The incoming HTTP request
            call_next: The next middleware or endpoint handler
            
        Returns:
            Response: Cached or fresh HTTP response
        """
        # Skip caching if disabled or not a GET request
        if not self.enabled or request.method != "GET":
            return await call_next(request)
        
        # Skip caching for certain endpoints
        if self._should_skip_caching(request):
            return await call_next(request)
        
        # Generate cache key
        cache_key = self._generate_cache_key(request)
        
        # Try to get from cache
        cached_response = self.cache.get(cache_key)
        if cached_response is not None:
            logger.debug(f"Serving cached response for: {request.url.path}")
            return self._create_response_from_cache(cached_response)
        
        # Process request and cache response
        response = await call_next(request)
        
        # Cache successful responses
        if self._should_cache_response(response):
            await self._cache_response(cache_key, response)
        
        return response
    
    def _should_skip_caching(self, request: Request) -> bool:
        """
        Determine if caching should be skipped for this request.
        
        Args:
            request: The HTTP request
            
        Returns:
            True if caching should be skipped
        """
        # Skip caching for health checks and admin endpoints
        skip_paths = ["/health", "/docs", "/redoc", "/openapi.json"]
        
        return any(request.url.path.startswith(path) for path in skip_paths)
    
    def _generate_cache_key(self, request: Request) -> str:
        """
        Generate a cache key based on request URL and query parameters.
        
        Args:
            request: The HTTP request
            
        Returns:
            Cache key string
        """
        # Include path and sorted query parameters for consistent keys
        path = request.url.path
        query_params = dict(request.query_params)
        
        # Sort query parameters for consistent key generation
        sorted_params = json.dumps(query_params, sort_keys=True)
        
        # Create hash of the key components
        key_string = f"{path}?{sorted_params}"
        cache_key = hashlib.md5(key_string.encode()).hexdigest()
        
        logger.debug(f"Generated cache key: {cache_key} for {path}")
        return cache_key
    
    def _should_cache_response(self, response: Response) -> bool:
        """
        Determine if a response should be cached.
        
        Args:
            response: The HTTP response
            
        Returns:
            True if response should be cached
        """
        # Only cache successful responses (2xx status codes)
        return 200 <= response.status_code < 300
    
    async def _cache_response(self, cache_key: str, response: Response) -> None:
        """
        Cache a response.
        
        Args:
            cache_key: The cache key
            response: The HTTP response to cache
        """
        try:
            # For JSONResponse, extract the content
            if isinstance(response, JSONResponse):
                # Get the response body
                response_body = response.body
                if response_body:
                    # Parse JSON content
                    content = json.loads(response_body.decode())
                    
                    # Cache the parsed content along with headers and status
                    cache_data = {
                        "content": content,
                        "status_code": response.status_code,
                        "headers": dict(response.headers)
                    }
                    
                    self.cache.set(cache_key, cache_data)
                    logger.debug(f"Cached response for key: {cache_key}")
        
        except Exception as e:
            logger.warning(f"Failed to cache response for key {cache_key}: {str(e)}")
    
    def _create_response_from_cache(self, cached_data: Dict[str, Any]) -> JSONResponse:
        """
        Create a response from cached data.
        
        Args:
            cached_data: The cached response data
            
        Returns:
            JSONResponse created from cached data
        """
        content = cached_data.get("content", {})
        status_code = cached_data.get("status_code", 200)
        headers = cached_data.get("headers", {})
        
        # Add cache headers
        headers["X-Cache"] = "HIT"
        headers["X-Cache-Backend"] = "memory"
        
        return JSONResponse(
            content=content,
            status_code=status_code,
            headers=headers
        )
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return self.cache.get_stats()
    
    def clear_cache(self) -> None:
        """Clear all cache entries."""
        self.cache.clear()
    
    def cleanup_expired_entries(self) -> int:
        """Clean up expired cache entries."""
        return self.cache.cleanup_expired()


def get_cache_instance() -> MemoryCache:
    """Get the global cache instance."""
    return _cache_instance