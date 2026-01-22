"""
Contest-related REST API endpoints for LeetCode FastAPI migration.

This module implements all contest-related endpoints with identical functionality
to the original TypeScript implementation, maintaining backward compatibility.
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query, HTTPException, Path
from pydantic import ValidationError

from app.core.dependencies import get_contest_service
from app.middleware.response_middleware import ResponseMiddleware
from app.models.exceptions import LeetCodeAPIError
from app.services.contest_service import ContestService

# Configure logger
logger = logging.getLogger(__name__)

# Create router for contest endpoints
router = APIRouter(tags=["Contests"])


@router.get("/contests")
async def get_all_contests(
    service: ContestService = Depends(get_contest_service)
):
    """
    Get all available contests from LeetCode.
    
    This endpoint provides a complete list of all contests including
    past, current, and upcoming contests.
    
    Args:
        service: Injected ContestService instance
        
    Returns:
        JSON response with all contests data
        
    Raises:
        503: If LeetCode API is unavailable
        500: If an internal error occurs
    """
    try:
        logger.info("Fetching all contests")
        
        contests = await service.get_all_contests()
        
        # Convert Contest models to dictionaries for JSON response
        contests_data = [contest.model_dump() for contest in contests]
        
        return ResponseMiddleware.success_response(
            data={"contests": contests_data},
            message=f"All contests retrieved successfully ({len(contests_data)} contests)"
        )
        
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error fetching all contests: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching all contests: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/contests/upcoming")
async def get_upcoming_contests(
    limit: Optional[int] = Query(None, ge=1, le=100, description="Number of upcoming contests to return (1-100)"),
    service: ContestService = Depends(get_contest_service)
):
    """
    Get upcoming contests that haven't started yet.
    
    This endpoint provides a list of contests that are scheduled
    to start in the future.
    
    Args:
        limit: Optional limit on number of contests to return
        service: Injected ContestService instance
        
    Returns:
        JSON response with upcoming contests data
        
    Raises:
        400: If limit parameter is invalid
        503: If LeetCode API is unavailable
        500: If an internal error occurs
    """
    try:
        logger.info(f"Fetching upcoming contests (limit: {limit})")
        
        upcoming_contests = await service.get_upcoming_contests(limit=limit)
        
        return ResponseMiddleware.success_response(
            data={"contests": upcoming_contests},
            message=f"Upcoming contests retrieved successfully ({len(upcoming_contests)} contests)"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid limit parameter: {limit} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error fetching upcoming contests: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching upcoming contests: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/contests/past")
async def get_past_contests(
    limit: Optional[int] = Query(None, ge=1, le=100, description="Number of past contests to return (1-100)"),
    days_back: int = Query(30, ge=1, le=365, description="Number of days to look back (1-365)"),
    service: ContestService = Depends(get_contest_service)
):
    """
    Get past contests that have already finished.
    
    This endpoint provides a list of contests that have already
    completed within the specified time range.
    
    Args:
        limit: Optional limit on number of contests to return
        days_back: Number of days to look back for past contests (default: 30)
        service: Injected ContestService instance
        
    Returns:
        JSON response with past contests data
        
    Raises:
        400: If parameters are invalid
        503: If LeetCode API is unavailable
        500: If an internal error occurs
    """
    try:
        logger.info(f"Fetching past contests (limit: {limit}, days_back: {days_back})")
        
        past_contests = await service.get_past_contests(
            limit=limit,
            days_back=days_back
        )
        
        return ResponseMiddleware.success_response(
            data={"contests": past_contests},
            message=f"Past contests retrieved successfully ({len(past_contests)} contests)"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid parameters for past contests: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error fetching past contests: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching past contests: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/contests/search")
async def search_contests(
    q: str = Query(..., description="Search query string"),
    limit: Optional[int] = Query(None, ge=1, le=100, description="Number of contests to return (1-100)"),
    service: ContestService = Depends(get_contest_service)
):
    """
    Search contests by title.
    
    This endpoint provides search functionality for contests
    based on title matching.
    
    Args:
        q: Search query string
        limit: Optional limit on number of results
        service: Injected ContestService instance
        
    Returns:
        JSON response with search results
        
    Raises:
        400: If query is empty or parameters are invalid
        503: If LeetCode API is unavailable
        500: If an internal error occurs
    """
    try:
        logger.info(f"Searching contests with query: '{q}' (limit: {limit})")
        
        search_results = await service.search_contests(
            query=q,
            limit=limit
        )
        
        return ResponseMiddleware.success_response(
            data={"contests": search_results},
            message=f"Search completed for '{q}' ({len(search_results)} results)"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid search query: '{q}' - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error searching contests with query '{q}': {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error searching contests with query '{q}': {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/contests/statistics")
async def get_contest_statistics(
    service: ContestService = Depends(get_contest_service)
):
    """
    Get general contest statistics.
    
    This endpoint provides overall statistics about contests
    including total counts and breakdowns by type.
    
    Args:
        service: Injected ContestService instance
        
    Returns:
        JSON response with contest statistics
        
    Raises:
        503: If LeetCode API is unavailable
        500: If an internal error occurs
    """
    try:
        logger.info("Fetching contest statistics")
        
        statistics = await service.get_contest_statistics()
        
        return ResponseMiddleware.success_response(
            data=statistics,
            message="Contest statistics retrieved successfully"
        )
        
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error fetching contest statistics: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching contest statistics: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/contests/year/{year}")
async def get_contests_by_year(
    year: int = Path(..., ge=2010, le=2100, description="Year to filter contests by (2010-2100)"),
    service: ContestService = Depends(get_contest_service)
):
    """
    Get contests from a specific year.
    
    This endpoint provides contests that took place or are scheduled
    to take place in the specified year.
    
    Args:
        year: Year to filter contests by
        service: Injected ContestService instance
        
    Returns:
        JSON response with contests from the specified year
        
    Raises:
        400: If year is invalid
        503: If LeetCode API is unavailable
        500: If an internal error occurs
    """
    try:
        logger.info(f"Fetching contests for year: {year}")
        
        year_contests = await service.get_contests_by_year(year)
        
        return ResponseMiddleware.success_response(
            data={"contests": year_contests, "year": year},
            message=f"Contests for year {year} retrieved successfully ({len(year_contests)} contests)"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid year parameter: {year} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error fetching contests for year {year}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching contests for year {year}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/contests/statistics")
async def get_contest_statistics(
    service: ContestService = Depends(get_contest_service)
):
    """
    Get general contest statistics.
    
    This endpoint provides overall statistics about contests
    including total counts and breakdowns by type.
    
    Args:
        service: Injected ContestService instance
        
    Returns:
        JSON response with contest statistics
        
    Raises:
        503: If LeetCode API is unavailable
        500: If an internal error occurs
    """
    try:
        logger.info("Fetching contest statistics")
        
        statistics = await service.get_contest_statistics()
        
        return ResponseMiddleware.success_response(
            data=statistics,
            message="Contest statistics retrieved successfully"
        )
        
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error fetching contest statistics: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching contest statistics: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/contests/{title_slug}")
async def get_contest_by_slug(
    title_slug: str = Path(..., description="Contest title slug (e.g., 'weekly-contest-123')"),
    service: ContestService = Depends(get_contest_service)
):
    """
    Get a specific contest by its title slug.
    
    This endpoint provides detailed information about a specific
    contest identified by its title slug.
    
    Args:
        title_slug: Contest title slug
        service: Injected ContestService instance
        
    Returns:
        JSON response with contest data
        
    Raises:
        400: If title_slug is invalid
        404: If contest is not found
        503: If LeetCode API is unavailable
        500: If an internal error occurs
    """
    try:
        logger.info(f"Fetching contest by slug: {title_slug}")
        
        contest_data = await service.get_contest_by_slug(title_slug)
        
        if contest_data is None:
            return ResponseMiddleware.error_response(
                error_key="NOT_FOUND",
                details=f"Contest with slug '{title_slug}' not found",
                status_code=404
            )
        
        return ResponseMiddleware.success_response(
            data=contest_data,
            message=f"Contest '{title_slug}' retrieved successfully"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid title_slug parameter: {title_slug} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for contest {title_slug}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching contest {title_slug}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


# Legacy endpoints for backward compatibility
@router.get("/allContests")
async def get_all_contests_legacy(
    service: ContestService = Depends(get_contest_service)
):
    """
    Legacy endpoint for all contests (backward compatibility).
    
    This endpoint maintains compatibility with the old API format.
    Redirects to the new contests endpoint.
    
    Args:
        service: Injected ContestService instance
        
    Returns:
        JSON response with all contests data
    """
    logger.info("Legacy all contests endpoint accessed")
    return await get_all_contests(service)


@router.get("/upcomingContests")
async def get_upcoming_contests_legacy(
    service: ContestService = Depends(get_contest_service)
):
    """
    Legacy endpoint for upcoming contests (backward compatibility).
    
    This endpoint maintains compatibility with the old API format.
    Redirects to the new upcoming contests endpoint.
    
    Args:
        service: Injected ContestService instance
        
    Returns:
        JSON response with upcoming contests data
    """
    logger.info("Legacy upcoming contests endpoint accessed")
    return await get_upcoming_contests(None, service)