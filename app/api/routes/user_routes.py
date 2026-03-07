"""
User-related REST API endpoints for LeetCode FastAPI migration.

This module implements all user-related endpoints with identical functionality
to the original TypeScript implementation, maintaining backward compatibility.
"""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query, HTTPException, Path, Request
from pydantic import ValidationError

from app.core.dependencies import get_user_service
from app.core.logging import logger
from app.middleware.response_middleware import ResponseMiddleware
from app.models.exceptions import (
    LeetCodeAPIError,
    UserNotFoundError,
    NetworkTimeoutError,
    DataProcessingError
)
from app.services.user_service import UserService

# Create router for user endpoints
router = APIRouter(tags=["Users"])


@router.get("/{username}")
async def get_user_profile(
    request: Request,
    username: str = Path(..., description="LeetCode username"),
    service: UserService = Depends(get_user_service)
):
    """
    Get comprehensive user profile data.
    
    This endpoint provides complete user profile information including
    badges, statistics, and submission data.
    
    Args:
        request: The incoming HTTP request
        username: LeetCode username
        service: Injected UserService instance
        
    Returns:
        JSON response with user profile data
        
    Raises:
        400: If username is invalid
        404: If user is not found
        503: If LeetCode API is unavailable
    """
    request_id = getattr(request.state, "request_id", "unknown")
    
    try:
        logger.info(f"Fetching user profile for: {username}", request_id=request_id)
        
        user_data = await service.get_user_profile(username)
        
        return ResponseMiddleware.success_response(
            data=user_data.model_dump(),
            message=f"User profile retrieved successfully for {username}"
        )
        
    except UserNotFoundError as e:
        # Add context before re-raising
        e.context["request_id"] = request_id
        e.context["endpoint"] = "/user/{username}"
        raise
    except (LeetCodeAPIError, NetworkTimeoutError) as e:
        # Add context before re-raising
        e.context["request_id"] = request_id
        e.context["endpoint"] = "/user/{username}"
        e.context["username"] = username
        raise
    except ValueError as e:
        # Convert to custom exception with context
        raise DataProcessingError(
            message=str(e),
            data_type="username",
            operation="validation",
            context={"request_id": request_id, "username": username}
        )
    except Exception as e:
        # Add context to generic exceptions
        logger.error(
            f"Unexpected error fetching user profile for {username}: {str(e)}",
            request_id=request_id
        )
        raise


@router.get("/{username}/badges")
async def get_user_badges(
    username: str = Path(..., description="LeetCode username"),
    service: UserService = Depends(get_user_service)
):
    """
    Get user badges information.
    
    This endpoint provides user's earned badges, active badge,
    and upcoming badges information.
    
    Args:
        username: LeetCode username
        service: Injected UserService instance
        
    Returns:
        JSON response with user badges data
        
    Raises:
        400: If username is invalid
        404: If user is not found
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching badges for user: {username}")
        
        badges_data = await service.get_user_badges(username)
        
        return ResponseMiddleware.success_response(
            data=badges_data,
            message=f"User badges retrieved successfully for {username}"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid username parameter: {username} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="MISSING_USERNAME",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for user {username} badges: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching badges for {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/{username}/solved")
async def get_user_solved_problems(
    username: str = Path(..., description="LeetCode username"),
    service: UserService = Depends(get_user_service)
):
    """
    Get user's solved problems statistics.
    
    This endpoint provides information about the user's solved problems
    including difficulty breakdown and submission statistics.
    
    Args:
        username: LeetCode username
        service: Injected UserService instance
        
    Returns:
        JSON response with solved problems data
        
    Raises:
        400: If username is invalid
        404: If user is not found
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching solved problems for user: {username}")
        
        question_progress = await service.get_question_progress(username)
        
        return ResponseMiddleware.success_response(
            data=question_progress,
            message=f"Solved problems retrieved successfully for {username}"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid username parameter: {username} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="MISSING_USERNAME",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for user {username} solved problems: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching solved problems for {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/{username}/contest")
async def get_user_contest_ranking(
    username: str = Path(..., description="LeetCode username"),
    service: UserService = Depends(get_user_service)
):
    """
    Get user's contest ranking information.
    
    This endpoint provides the user's contest ranking, rating,
    and contest participation statistics.
    
    Args:
        username: LeetCode username
        service: Injected UserService instance
        
    Returns:
        JSON response with contest ranking data
        
    Raises:
        400: If username is invalid
        404: If user is not found
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching contest ranking for user: {username}")
        
        contest_data = await service.get_contest_ranking(username)
        
        return ResponseMiddleware.success_response(
            data=contest_data,
            message=f"Contest ranking retrieved successfully for {username}"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid username parameter: {username} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="MISSING_USERNAME",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for user {username} contest ranking: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching contest ranking for {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/{username}/contest/history")
async def get_user_contest_history(
    username: str = Path(..., description="LeetCode username"),
    service: UserService = Depends(get_user_service)
):
    """
    Get user's contest history.
    
    This endpoint provides detailed contest history including
    past contest performances and rankings.
    
    Args:
        username: LeetCode username
        service: Injected UserService instance
        
    Returns:
        JSON response with contest history data
        
    Raises:
        400: If username is invalid
        404: If user is not found
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching contest history for user: {username}")
        
        # Contest history is part of the contest ranking data
        contest_data = await service.get_contest_ranking(username)
        
        return ResponseMiddleware.success_response(
            data=contest_data,
            message=f"Contest history retrieved successfully for {username}"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid username parameter: {username} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="MISSING_USERNAME",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for user {username} contest history: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching contest history for {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/{username}/submission")
async def get_user_submissions(
    username: str = Path(..., description="LeetCode username"),
    limit: int = Query(20, ge=1, le=100, description="Number of submissions to return (1-100)"),
    service: UserService = Depends(get_user_service)
):
    """
    Get user's recent submissions.
    
    This endpoint provides the user's recent submissions with
    configurable limit parameter.
    
    Args:
        username: LeetCode username
        limit: Number of submissions to return (default: 20, max: 100)
        service: Injected UserService instance
        
    Returns:
        JSON response with recent submissions data
        
    Raises:
        400: If username is invalid or limit is out of range
        404: If user is not found
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching submissions for user: {username} (limit: {limit})")
        
        submissions = await service.get_recent_submissions(username, limit)
        
        return ResponseMiddleware.success_response(
            data=submissions,
            message=f"Recent submissions retrieved successfully for {username}"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid parameter for user {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for user {username} submissions: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching submissions for {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/{username}/acSubmission")
async def get_user_ac_submissions(
    username: str = Path(..., description="LeetCode username"),
    limit: int = Query(20, ge=1, le=100, description="Number of accepted submissions to return (1-100)"),
    service: UserService = Depends(get_user_service)
):
    """
    Get user's recent accepted submissions.
    
    This endpoint provides the user's recent accepted submissions
    with configurable limit parameter.
    
    Args:
        username: LeetCode username
        limit: Number of accepted submissions to return (default: 20, max: 100)
        service: Injected UserService instance
        
    Returns:
        JSON response with recent accepted submissions data
        
    Raises:
        400: If username is invalid or limit is out of range
        404: If user is not found
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching AC submissions for user: {username} (limit: {limit})")
        
        submissions = await service.get_recent_ac_submissions(username, limit)
        
        return ResponseMiddleware.success_response(
            data=submissions,
            message=f"Recent accepted submissions retrieved successfully for {username}"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid parameter for user {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for user {username} AC submissions: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching AC submissions for {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/{username}/calendar")
async def get_user_calendar(
    username: str = Path(..., description="LeetCode username"),
    year: Optional[int] = Query(None, ge=2000, le=2100, description="Year for calendar data (2000-2100)"),
    service: UserService = Depends(get_user_service)
):
    """
    Get user's submission calendar.
    
    This endpoint provides the user's submission calendar data
    for a specific year or current year if not specified.
    
    Args:
        username: LeetCode username
        year: Year for calendar data (optional, defaults to current year)
        service: Injected UserService instance
        
    Returns:
        JSON response with calendar data
        
    Raises:
        400: If username is invalid or year is out of range
        404: If user is not found
        503: If LeetCode API is unavailable
    """
    try:
        # Use current year if not specified
        if year is None:
            year = datetime.now().year
            
        logger.info(f"Fetching calendar for user: {username} (year: {year})")
        
        calendar_data = await service.get_user_calendar(username, year)
        
        return ResponseMiddleware.success_response(
            data=calendar_data,
            message=f"Calendar data retrieved successfully for {username}"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid parameter for user {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for user {username} calendar: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching calendar for {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/{username}/skill")
async def get_user_skill_stats(
    username: str = Path(..., description="LeetCode username"),
    service: UserService = Depends(get_user_service)
):
    """
    Get user's skill/topic statistics.
    
    This endpoint provides the user's performance statistics
    across different programming topics and skills.
    
    Args:
        username: LeetCode username
        service: Injected UserService instance
        
    Returns:
        JSON response with skill statistics data
        
    Raises:
        400: If username is invalid
        404: If user is not found
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching skill stats for user: {username}")
        
        skill_stats = await service.get_skill_stats(username)
        
        return ResponseMiddleware.success_response(
            data=skill_stats,
            message=f"Skill statistics retrieved successfully for {username}"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid username parameter: {username} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="MISSING_USERNAME",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for user {username} skill stats: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching skill stats for {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/{username}/profile")
async def get_user_profile_simple(
    username: str = Path(..., description="LeetCode username"),
    service: UserService = Depends(get_user_service)
):
    """
    Get simplified user profile data.
    
    This endpoint provides basic user profile information
    in a simplified format for lightweight requests.
    
    Args:
        username: LeetCode username
        service: Injected UserService instance
        
    Returns:
        JSON response with simplified profile data
        
    Raises:
        400: If username is invalid
        404: If user is not found
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching simple profile for user: {username}")
        
        profile_data = await service.get_user_profile_simple(username)
        
        return ResponseMiddleware.success_response(
            data=profile_data,
            message=f"User profile retrieved successfully for {username}"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid username parameter: {username} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="MISSING_USERNAME",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for user {username} profile: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching profile for {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/{username}/language")
async def get_user_language_stats(
    username: str = Path(..., description="LeetCode username"),
    service: UserService = Depends(get_user_service)
):
    """
    Get user's programming language statistics.
    
    This endpoint provides the user's submission statistics
    broken down by programming language.
    
    Args:
        username: LeetCode username
        service: Injected UserService instance
        
    Returns:
        JSON response with language statistics data
        
    Raises:
        400: If username is invalid
        404: If user is not found
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching language stats for user: {username}")
        
        language_stats = await service.get_language_stats(username)
        
        return ResponseMiddleware.success_response(
            data=language_stats,
            message=f"Language statistics retrieved successfully for {username}"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid username parameter: {username} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="MISSING_USERNAME",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for user {username} language stats: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching language stats for {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/{username}/progress")
async def get_user_progress(
    username: str = Path(..., description="LeetCode username"),
    service: UserService = Depends(get_user_service)
):
    """
    Get user's question progress statistics.
    
    This endpoint provides detailed progress information
    including solved problems by difficulty and category.
    
    Args:
        username: LeetCode username
        service: Injected UserService instance
        
    Returns:
        JSON response with progress data
        
    Raises:
        400: If username is invalid
        404: If user is not found
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching progress for user: {username}")
        
        progress_data = await service.get_question_progress(username)
        
        return ResponseMiddleware.success_response(
            data=progress_data,
            message=f"Progress data retrieved successfully for {username}"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid username parameter: {username} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="MISSING_USERNAME",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for user {username} progress: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching progress for {username}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


# Legacy endpoints for backward compatibility
@router.get("/userProfile/{username}")
async def get_user_profile_legacy(
    username: str = Path(..., description="LeetCode username"),
    service: UserService = Depends(get_user_service)
):
    """
    Legacy endpoint for user profile (backward compatibility).
    
    This endpoint maintains compatibility with the old API format.
    Redirects to the new user profile endpoint.
    
    Args:
        username: LeetCode username
        service: Injected UserService instance
        
    Returns:
        JSON response with user profile data
    """
    logger.info(f"Legacy profile endpoint accessed for user: {username}")
    return await get_user_profile_simple(username, service)


@router.get("/skillStats/{username}")
async def get_skill_stats_legacy(
    username: str = Path(..., description="LeetCode username"),
    service: UserService = Depends(get_user_service)
):
    """
    Legacy endpoint for skill statistics (backward compatibility).
    
    This endpoint maintains compatibility with the old API format.
    Redirects to the new skill stats endpoint.
    
    Args:
        username: LeetCode username
        service: Injected UserService instance
        
    Returns:
        JSON response with skill statistics data
    """
    logger.info(f"Legacy skill stats endpoint accessed for user: {username}")
    return await get_user_skill_stats(username, service)


@router.get("/userProfileUserQuestionProgressV2/{username}")
async def get_user_question_progress_legacy(
    username: str = Path(..., description="LeetCode username"),
    service: UserService = Depends(get_user_service)
):
    """
    Legacy endpoint for user question progress (backward compatibility).
    
    This endpoint maintains compatibility with the old API format.
    Redirects to the new progress endpoint.
    
    Args:
        username: LeetCode username (called userSlug in original)
        service: Injected UserService instance
        
    Returns:
        JSON response with question progress data
    """
    logger.info(f"Legacy question progress endpoint accessed for user: {username}")
    return await get_user_progress(username, service)


@router.get("/userContestRankingInfo/{username}")
async def get_user_contest_ranking_legacy(
    username: str = Path(..., description="LeetCode username"),
    service: UserService = Depends(get_user_service)
):
    """
    Legacy endpoint for user contest ranking (backward compatibility).
    
    This endpoint maintains compatibility with the old API format.
    Redirects to the new contest ranking endpoint.
    
    Args:
        username: LeetCode username
        service: Injected UserService instance
        
    Returns:
        JSON response with contest ranking data
    """
    logger.info(f"Legacy contest ranking endpoint accessed for user: {username}")
    return await get_user_contest_ranking(username, service)