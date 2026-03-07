"""
Logging utility module using Loguru.

This module provides centralized logging configuration and helper functions
for the LeetCode FastAPI application.

Features:
- Console handler with colors
- File handler with plain text
- Log rotation (daily), retention (30 days), compression (zip)
- Automatic logs/ directory creation
- Helper functions for common logging operations
"""

from loguru import logger
from typing import Any, Dict, Optional
import sys
from pathlib import Path


# Configuration
LOG_DIR = Path("logs")
LOG_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
    "<level>{level: <8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
    "<level>{message}</level>"
)


def setup_logging(
    log_level: str = "INFO",
    log_to_file: bool = True,
    log_rotation: str = "1 day",
    log_retention: str = "30 days",
    log_compression: str = "zip"
) -> None:
    """
    Configure Loguru logger with file and console outputs.
    
    Args:
        log_level: Minimum log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_to_file: Whether to write logs to files
        log_rotation: When to rotate logs ("1 day", "100 MB", etc.)
        log_retention: How long to keep old logs
        log_compression: Compression format for rotated logs
    """
    # Remove default handler
    logger.remove()
    
    # Add console handler with colors
    logger.add(
        sys.stderr,
        format=LOG_FORMAT,
        level=log_level,
        colorize=True,
    )
    
    # Add file handler if enabled
    if log_to_file:
        # Create logs directory if it doesn't exist
        LOG_DIR.mkdir(exist_ok=True)
        
        log_file = LOG_DIR / "app_{time:YYYY-MM-DD_HH-mm-ss}.log"
        
        logger.add(
            log_file,
            format=LOG_FORMAT,
            level=log_level,
            rotation=log_rotation,
            retention=log_retention,
            compression=log_compression,
            colorize=False,  # No colors in files
            backtrace=True,  # Include full traceback
            diagnose=True,   # Include variable values
        )


def get_logger(name: str = __name__):
    """
    Get a logger instance with the specified name.
    
    Args:
        name: Name for the logger (typically __name__)
    
    Returns:
        Logger instance bound with the module name
    """
    return logger.bind(module=name)


def log_info(message: str, **kwargs):
    """
    Log info message with optional context.
    
    Args:
        message: The log message
        **kwargs: Additional context to include in the log
    """
    logger.info(message, **kwargs)


def log_error(message: str, **kwargs):
    """
    Log error message with optional context.
    
    Args:
        message: The log message
        **kwargs: Additional context to include in the log
    """
    logger.error(message, **kwargs)


def log_warning(message: str, **kwargs):
    """
    Log warning message with optional context.
    
    Args:
        message: The log message
        **kwargs: Additional context to include in the log
    """
    logger.warning(message, **kwargs)


def log_debug(message: str, **kwargs):
    """
    Log debug message with optional context.
    
    Args:
        message: The log message
        **kwargs: Additional context to include in the log
    """
    logger.debug(message, **kwargs)


def log_exception(
    exc: Exception,
    context: Optional[Dict[str, Any]] = None,
    traceback_str: Optional[str] = None
):
    """
    Log exception with full context and traceback.
    
    Args:
        exc: The exception to log
        context: Additional context (request_id, endpoint, etc.)
        traceback_str: Pre-formatted traceback string (optional)
    """
    context = context or {}
    
    logger.error(
        f"Exception occurred: {type(exc).__name__}: {str(exc)}",
        exception=exc,
        context=context,
        traceback=traceback_str
    )
