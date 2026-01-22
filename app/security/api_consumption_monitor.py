"""
Security monitoring for external API consumption (OWASP API10:2023).

This module provides security monitoring and validation for unsafe consumption
of external APIs, specifically focusing on the LeetCode GraphQL API.
"""

import logging
import time
import json
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import re
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class SecurityEvent:
    """Represents a security-related event during API consumption."""
    timestamp: datetime
    event_type: str
    severity: str  # "low", "medium", "high", "critical"
    description: str
    details: Dict[str, Any] = field(default_factory=dict)
    source_ip: Optional[str] = None
    user_agent: Optional[str] = None


class APIConsumptionMonitor:
    """
    Monitors external API consumption for security threats and anomalies.
    
    Implements security controls for OWASP API10:2023 - Unsafe Consumption of APIs.
    """
    
    def __init__(self):
        self.security_events: List[SecurityEvent] = []
        self.request_metrics: Dict[str, Any] = {
            "total_requests": 0,
            "failed_requests": 0,
            "large_responses": 0,
            "suspicious_patterns": 0,
            "last_reset": datetime.now()
        }
        
        # Security thresholds
        self.max_response_size = 10 * 1024 * 1024  # 10MB
        self.max_request_rate = 100  # requests per minute
        self.max_error_rate = 0.1  # 10% error rate threshold
        
        # Suspicious patterns to detect
        self.suspicious_patterns = [
            r'<script[^>]*>.*?</script>',  # Script injection
            r'javascript:',  # JavaScript URLs
            r'data:text/html',  # Data URLs
            r'vbscript:',  # VBScript URLs
            r'on\w+\s*=',  # Event handlers
            r'expression\s*\(',  # CSS expressions
            r'import\s+',  # ES6 imports
            r'require\s*\(',  # CommonJS requires
            r'eval\s*\(',  # Eval calls
            r'Function\s*\(',  # Function constructor
            r'setTimeout\s*\(',  # setTimeout calls
            r'setInterval\s*\(',  # setInterval calls
        ]
        
        # Compile patterns for performance
        self.compiled_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.suspicious_patterns]

    def validate_request_data(self, query: str, variables: Optional[Dict[str, Any]] = None) -> bool:
        """
        Validate outgoing request data for security issues.
        
        Args:
            query: GraphQL query string
            variables: Query variables
            
        Returns:
            True if request is safe, False otherwise
        """
        try:
            # Check query size
            if len(query) > 100000:  # 100KB limit
                self._log_security_event(
                    "oversized_query",
                    "medium",
                    f"Query size exceeds limit: {len(query)} bytes",
                    {"query_size": len(query)}
                )
                return False
            
            # Check for suspicious patterns in query
            for pattern in self.compiled_patterns:
                if pattern.search(query):
                    self._log_security_event(
                        "suspicious_query_pattern",
                        "high",
                        f"Suspicious pattern detected in query: {pattern.pattern}",
                        {"query_snippet": query[:200], "pattern": pattern.pattern}
                    )
                    return False
            
            # Check variables if provided
            if variables:
                variables_str = json.dumps(variables)
                
                # Check variables size
                if len(variables_str) > 50000:  # 50KB limit
                    self._log_security_event(
                        "oversized_variables",
                        "medium",
                        f"Variables size exceeds limit: {len(variables_str)} bytes",
                        {"variables_size": len(variables_str)}
                    )
                    return False
                
                # Check for suspicious patterns in variables
                for pattern in self.compiled_patterns:
                    if pattern.search(variables_str):
                        self._log_security_event(
                            "suspicious_variables_pattern",
                            "high",
                            f"Suspicious pattern detected in variables: {pattern.pattern}",
                            {"variables_snippet": variables_str[:200], "pattern": pattern.pattern}
                        )
                        return False
            
            return True
            
        except Exception as e:
            self._log_security_event(
                "request_validation_error",
                "medium",
                f"Error validating request data: {str(e)}",
                {"error": str(e)}
            )
            return False

    def validate_response_data(self, response_data: Dict[str, Any], response_size: int) -> bool:
        """
        Validate incoming response data for security issues.
        
        Args:
            response_data: Parsed response data
            response_size: Size of response in bytes
            
        Returns:
            True if response is safe, False otherwise
        """
        try:
            # Check response size
            if response_size > self.max_response_size:
                self._log_security_event(
                    "oversized_response",
                    "high",
                    f"Response size exceeds limit: {response_size} bytes",
                    {"response_size": response_size, "limit": self.max_response_size}
                )
                self.request_metrics["large_responses"] += 1
                return False
            
            # Check for suspicious content in response
            response_str = json.dumps(response_data)
            
            for pattern in self.compiled_patterns:
                matches = pattern.findall(response_str)
                if matches:
                    self._log_security_event(
                        "suspicious_response_content",
                        "high",
                        f"Suspicious content detected in response: {pattern.pattern}",
                        {
                            "pattern": pattern.pattern,
                            "matches_count": len(matches),
                            "sample_matches": matches[:5]  # First 5 matches
                        }
                    )
                    self.request_metrics["suspicious_patterns"] += 1
                    return False
            
            # Check for excessively nested structures (potential DoS)
            max_depth = self._calculate_json_depth(response_data)
            if max_depth > 20:  # Reasonable nesting limit
                self._log_security_event(
                    "excessive_nesting",
                    "medium",
                    f"Response has excessive nesting depth: {max_depth}",
                    {"nesting_depth": max_depth}
                )
                return False
            
            # Check for excessively large arrays (potential DoS)
            large_arrays = self._find_large_arrays(response_data)
            if large_arrays:
                self._log_security_event(
                    "large_arrays_detected",
                    "medium",
                    f"Large arrays detected in response: {large_arrays}",
                    {"large_arrays": large_arrays}
                )
                return False
            
            return True
            
        except Exception as e:
            self._log_security_event(
                "response_validation_error",
                "medium",
                f"Error validating response data: {str(e)}",
                {"error": str(e)}
            )
            return False

    def monitor_request_metrics(self, success: bool, response_time: float, error_type: Optional[str] = None):
        """
        Monitor request metrics for anomaly detection.
        
        Args:
            success: Whether the request was successful
            response_time: Request response time in seconds
            error_type: Type of error if request failed
        """
        self.request_metrics["total_requests"] += 1
        
        if not success:
            self.request_metrics["failed_requests"] += 1
            
            # Check error rate
            error_rate = self.request_metrics["failed_requests"] / self.request_metrics["total_requests"]
            if error_rate > self.max_error_rate:
                self._log_security_event(
                    "high_error_rate",
                    "medium",
                    f"High error rate detected: {error_rate:.2%}",
                    {
                        "error_rate": error_rate,
                        "total_requests": self.request_metrics["total_requests"],
                        "failed_requests": self.request_metrics["failed_requests"],
                        "error_type": error_type
                    }
                )
        
        # Monitor response time anomalies
        if response_time > 30.0:  # 30 second threshold
            self._log_security_event(
                "slow_response",
                "low",
                f"Unusually slow response: {response_time:.2f}s",
                {"response_time": response_time}
            )

    def check_rate_limiting(self) -> bool:
        """
        Check if current request rate is within acceptable limits.
        
        Returns:
            True if rate is acceptable, False if rate limit exceeded
        """
        now = datetime.now()
        time_window = now - timedelta(minutes=1)
        
        # Count recent requests (simplified - in production use proper sliding window)
        recent_requests = sum(
            1 for event in self.security_events
            if event.timestamp > time_window and event.event_type == "api_request"
        )
        
        if recent_requests > self.max_request_rate:
            self._log_security_event(
                "rate_limit_exceeded",
                "high",
                f"Request rate limit exceeded: {recent_requests} requests/minute",
                {"request_rate": recent_requests, "limit": self.max_request_rate}
            )
            return False
        
        return True

    def sanitize_error_message(self, error_message: str) -> str:
        """
        Sanitize error messages to prevent information disclosure.
        
        Args:
            error_message: Original error message
            
        Returns:
            Sanitized error message
        """
        # Remove potentially sensitive information
        sensitive_patterns = [
            r'password[=:]\s*\S+',
            r'token[=:]\s*\S+',
            r'key[=:]\s*\S+',
            r'secret[=:]\s*\S+',
            r'api[_-]?key[=:]\s*\S+',
            r'authorization[=:]\s*\S+',
            r'bearer\s+\S+',
            r'/home/\S+',
            r'C:\\[^\\]+\\',
            r'__pycache__',
            r'\.pyc',
            r'traceback',
            r'stack trace',
        ]
        
        sanitized = error_message
        for pattern in sensitive_patterns:
            sanitized = re.sub(pattern, '[REDACTED]', sanitized, flags=re.IGNORECASE)
        
        # Limit error message length
        if len(sanitized) > 500:
            sanitized = sanitized[:497] + "..."
        
        return sanitized

    def get_security_summary(self) -> Dict[str, Any]:
        """
        Get a summary of security events and metrics.
        
        Returns:
            Dictionary containing security summary
        """
        now = datetime.now()
        last_24h = now - timedelta(hours=24)
        
        recent_events = [
            event for event in self.security_events
            if event.timestamp > last_24h
        ]
        
        severity_counts = {}
        event_type_counts = {}
        
        for event in recent_events:
            severity_counts[event.severity] = severity_counts.get(event.severity, 0) + 1
            event_type_counts[event.event_type] = event_type_counts.get(event.event_type, 0) + 1
        
        return {
            "monitoring_period": "24 hours",
            "total_events": len(recent_events),
            "severity_breakdown": severity_counts,
            "event_type_breakdown": event_type_counts,
            "request_metrics": self.request_metrics.copy(),
            "high_severity_events": [
                {
                    "timestamp": event.timestamp.isoformat(),
                    "type": event.event_type,
                    "description": event.description
                }
                for event in recent_events
                if event.severity in ["high", "critical"]
            ][-10:]  # Last 10 high severity events
        }

    def _log_security_event(self, event_type: str, severity: str, description: str, details: Dict[str, Any]):
        """Log a security event."""
        event = SecurityEvent(
            timestamp=datetime.now(),
            event_type=event_type,
            severity=severity,
            description=description,
            details=details
        )
        
        self.security_events.append(event)
        
        # Log to application logger
        log_level = {
            "low": logging.INFO,
            "medium": logging.WARNING,
            "high": logging.ERROR,
            "critical": logging.CRITICAL
        }.get(severity, logging.WARNING)
        
        logger.log(
            log_level,
            f"Security Event [{event_type}]: {description}",
            extra={"security_event": event, "details": details}
        )
        
        # Keep only recent events to prevent memory issues
        cutoff = datetime.now() - timedelta(days=7)
        self.security_events = [
            event for event in self.security_events
            if event.timestamp > cutoff
        ]

    def _calculate_json_depth(self, obj: Any, current_depth: int = 0) -> int:
        """Calculate the maximum nesting depth of a JSON object."""
        if current_depth > 50:  # Prevent infinite recursion
            return current_depth
        
        if isinstance(obj, dict):
            if not obj:
                return current_depth
            return max(
                self._calculate_json_depth(value, current_depth + 1)
                for value in obj.values()
            )
        elif isinstance(obj, list):
            if not obj:
                return current_depth
            return max(
                self._calculate_json_depth(item, current_depth + 1)
                for item in obj
            )
        else:
            return current_depth

    def _find_large_arrays(self, obj: Any, path: str = "", threshold: int = 10000) -> List[str]:
        """Find arrays that exceed size threshold."""
        large_arrays = []
        
        if isinstance(obj, dict):
            for key, value in obj.items():
                new_path = f"{path}.{key}" if path else key
                large_arrays.extend(self._find_large_arrays(value, new_path, threshold))
        elif isinstance(obj, list):
            if len(obj) > threshold:
                large_arrays.append(f"{path} (size: {len(obj)})")
            # Check first few items to avoid performance issues
            for i, item in enumerate(obj[:10]):
                new_path = f"{path}[{i}]"
                large_arrays.extend(self._find_large_arrays(item, new_path, threshold))
        
        return large_arrays


# Global monitor instance
api_monitor = APIConsumptionMonitor()