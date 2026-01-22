"""
Problem-related REST API endpoints for LeetCode FastAPI migration.

This module implements all problem-related endpoints with identical functionality
to the original TypeScript implementation, maintaining backward compatibility.
"""

import logging
from typing import Optional, List

from fastapi import APIRouter, Depends, Query, HTTPException, Path
from pydantic import ValidationError

from app.core.dependencies import get_problem_service
from app.middleware.response_middleware import ResponseMiddleware
from app.models.exceptions import LeetCodeAPIError
from app.services.problem_service import ProblemService

# Configure logger
logger = logging.getLogger(__name__)

# Create router for problem endpoints
router = APIRouter(tags=["Problems"])


@router.get("/dailyProblem")
async def get_daily_problem(
    service: ProblemService = Depends(get_problem_service)
):
    """
    Get the current daily coding challenge problem.
    
    This endpoint provides the daily problem with complete information
    including problem details, hints, and code snippets.
    
    Args:
        service: Injected ProblemService instance
        
    Returns:
        JSON response with daily problem data
        
    Raises:
        503: If LeetCode API is unavailable
        500: If no daily problem is available
    """
    try:
        logger.info("Fetching daily problem")
        
        daily_problem = await service.get_daily_problem()
        
        return ResponseMiddleware.success_response(
            data=daily_problem.model_dump(),
            message="Daily problem retrieved successfully"
        )
        
    except ValueError as e:
        logger.warning(f"No daily problem available: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="NOT_FOUND",
            details=str(e),
            status_code=404
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error fetching daily problem: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching daily problem: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/select")
async def get_problem_by_slug(
    titleSlug: str = Query(..., description="Problem title slug (e.g., 'two-sum')"),
    service: ProblemService = Depends(get_problem_service)
):
    """
    Get a specific problem by its title slug.
    
    This endpoint provides complete problem information including
    content, hints, code snippets, and similar questions.
    
    Args:
        titleSlug: Problem title slug
        service: Injected ProblemService instance
        
    Returns:
        JSON response with problem data
        
    Raises:
        400: If titleSlug is invalid
        404: If problem is not found
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching problem by slug: {titleSlug}")
        
        problem = await service.get_problem_by_slug(titleSlug)
        
        return ResponseMiddleware.success_response(
            data=problem.model_dump(),
            message=f"Problem '{titleSlug}' retrieved successfully"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid titleSlug parameter: {titleSlug} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="MISSING_TITLE_SLUG",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for problem {titleSlug}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching problem {titleSlug}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/problems")
async def get_problems_list(
    categorySlug: str = Query("", description="Category slug (e.g., 'algorithms', 'database')"),
    limit: int = Query(50, ge=1, le=100, description="Number of problems to return (1-100)"),
    skip: int = Query(0, ge=0, description="Number of problems to skip for pagination"),
    tags: Optional[str] = Query(None, description="Comma-separated list of topic tags"),
    difficulty: Optional[str] = Query(None, description="Difficulty level (Easy, Medium, Hard)"),
    service: ProblemService = Depends(get_problem_service)
):
    """
    Get a list of problems with optional filtering and pagination.
    
    This endpoint provides a paginated list of problems with support
    for filtering by category, difficulty, and topic tags.
    
    Args:
        categorySlug: Category to filter by (default: "")
        limit: Maximum number of problems to return (default: 50, max: 100)
        skip: Number of problems to skip for pagination (default: 0)
        tags: Comma-separated list of topic tags to filter by
        difficulty: Difficulty level filter
        service: Injected ProblemService instance
        
    Returns:
        JSON response with problems list data
        
    Raises:
        400: If parameters are invalid
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching problems list (category: {categorySlug}, limit: {limit}, skip: {skip})")
        
        # Build filters based on query parameters
        filters = {}
        
        if difficulty:
            valid_difficulties = ["Easy", "Medium", "Hard"]
            if difficulty not in valid_difficulties:
                raise ValueError(f"Difficulty must be one of: {', '.join(valid_difficulties)}")
            filters["difficulty"] = difficulty.upper()
        
        if tags:
            # Parse comma-separated tags
            tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()]
            if tag_list:
                filters["tags"] = tag_list
        
        problems_data = await service.get_problems_list(
            category_slug=categorySlug,
            limit=limit,
            skip=skip,
            filters=filters if filters else None
        )
        
        return ResponseMiddleware.success_response(
            data=problems_data,
            message=f"Problems list retrieved successfully ({len(problems_data.get('questions', []))} problems)"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid parameters for problems list: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error fetching problems list: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching problems list: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/problems/difficulty/{difficulty}")
async def get_problems_by_difficulty(
    difficulty: str = Path(..., description="Difficulty level (Easy, Medium, Hard)"),
    limit: int = Query(50, ge=1, le=100, description="Number of problems to return (1-100)"),
    skip: int = Query(0, ge=0, description="Number of problems to skip for pagination"),
    service: ProblemService = Depends(get_problem_service)
):
    """
    Get problems filtered by difficulty level.
    
    This endpoint provides problems filtered by a specific difficulty
    level with pagination support.
    
    Args:
        difficulty: Difficulty level (Easy, Medium, Hard)
        limit: Maximum number of problems to return (default: 50)
        skip: Number of problems to skip for pagination (default: 0)
        service: Injected ProblemService instance
        
    Returns:
        JSON response with filtered problems data
        
    Raises:
        400: If difficulty is invalid or parameters are out of range
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching problems by difficulty: {difficulty} (limit: {limit}, skip: {skip})")
        
        problems_data = await service.get_problems_by_difficulty(
            difficulty=difficulty,
            limit=limit,
            skip=skip
        )
        
        return ResponseMiddleware.success_response(
            data=problems_data,
            message=f"{difficulty} problems retrieved successfully ({len(problems_data.get('questions', []))} problems)"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid difficulty parameter: {difficulty} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error fetching {difficulty} problems: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching {difficulty} problems: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/problems/tags")
async def get_problems_by_tags(
    tags: str = Query(..., description="Comma-separated list of topic tag slugs"),
    limit: int = Query(50, ge=1, le=100, description="Number of problems to return (1-100)"),
    skip: int = Query(0, ge=0, description="Number of problems to skip for pagination"),
    service: ProblemService = Depends(get_problem_service)
):
    """
    Get problems filtered by topic tags.
    
    This endpoint provides problems that match the specified topic tags
    with pagination support.
    
    Args:
        tags: Comma-separated list of topic tag slugs
        limit: Maximum number of problems to return (default: 50)
        skip: Number of problems to skip for pagination (default: 0)
        service: Injected ProblemService instance
        
    Returns:
        JSON response with filtered problems data
        
    Raises:
        400: If tags are invalid or parameters are out of range
        503: If LeetCode API is unavailable
    """
    try:
        # Parse comma-separated tags
        tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()]
        
        logger.info(f"Fetching problems by tags: {tag_list} (limit: {limit}, skip: {skip})")
        
        problems_data = await service.get_problems_by_tags(
            tags=tag_list,
            limit=limit,
            skip=skip
        )
        
        return ResponseMiddleware.success_response(
            data=problems_data,
            message=f"Problems with tags {tag_list} retrieved successfully ({len(problems_data.get('questions', []))} problems)"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid tags parameter: {tags} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error fetching problems by tags {tags}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching problems by tags {tags}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/problems/search")
async def search_problems(
    q: str = Query(..., description="Search query string"),
    limit: int = Query(50, ge=1, le=100, description="Number of problems to return (1-100)"),
    skip: int = Query(0, ge=0, description="Number of problems to skip for pagination"),
    service: ProblemService = Depends(get_problem_service)
):
    """
    Search problems by title or content.
    
    This endpoint provides search functionality for problems
    based on title or content matching.
    
    Args:
        q: Search query string
        limit: Maximum number of problems to return (default: 50)
        skip: Number of problems to skip for pagination (default: 0)
        service: Injected ProblemService instance
        
    Returns:
        JSON response with search results
        
    Raises:
        400: If query is empty or parameters are invalid
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Searching problems with query: '{q}' (limit: {limit}, skip: {skip})")
        
        search_results = await service.search_problems(
            query=q,
            limit=limit,
            skip=skip
        )
        
        return ResponseMiddleware.success_response(
            data=search_results,
            message=f"Search completed for '{q}' ({len(search_results.get('questions', []))} results)"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid search query: '{q}' - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error searching problems with query '{q}': {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error searching problems with query '{q}': {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/problems/random")
async def get_random_problem(
    difficulty: Optional[str] = Query(None, description="Difficulty level filter (Easy, Medium, Hard)"),
    tags: Optional[str] = Query(None, description="Comma-separated list of topic tags"),
    service: ProblemService = Depends(get_problem_service)
):
    """
    Get a random problem with optional filtering.
    
    This endpoint provides a randomly selected problem, optionally
    filtered by difficulty and/or topic tags.
    
    Args:
        difficulty: Optional difficulty level filter
        tags: Optional comma-separated list of topic tags
        service: Injected ProblemService instance
        
    Returns:
        JSON response with random problem data
        
    Raises:
        400: If filters are invalid
        404: If no problems match the criteria
        503: If LeetCode API is unavailable
    """
    try:
        # Parse tags if provided
        tag_list = None
        if tags:
            tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()]
        
        logger.info(f"Fetching random problem (difficulty: {difficulty}, tags: {tag_list})")
        
        random_problem = await service.get_random_problem(
            difficulty=difficulty,
            tags=tag_list
        )
        
        return ResponseMiddleware.success_response(
            data=random_problem.model_dump(),
            message="Random problem retrieved successfully"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid parameters for random problem: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="VALIDATION_ERROR",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error fetching random problem: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching random problem: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/officialSolution")
async def get_official_solution(
    titleSlug: str = Query(..., description="Problem title slug"),
    service: ProblemService = Depends(get_problem_service)
):
    """
    Get the official solution for a specific problem.
    
    This endpoint provides the official LeetCode solution
    for a problem if available.
    
    Args:
        titleSlug: Problem title slug
        service: Injected ProblemService instance
        
    Returns:
        JSON response with official solution data
        
    Raises:
        400: If titleSlug is invalid
        404: If problem or solution is not found
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching official solution for problem: {titleSlug}")
        
        solution_data = await service.get_official_solution(titleSlug)
        
        return ResponseMiddleware.success_response(
            data=solution_data,
            message=f"Official solution retrieved successfully for '{titleSlug}'"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid titleSlug or solution not found: {titleSlug} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="MISSING_TITLE_SLUG",
            details=str(e),
            status_code=400 if "empty" in str(e).lower() else 404
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for solution {titleSlug}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching solution for {titleSlug}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


@router.get("/problems/{titleSlug}/stats")
async def get_problem_stats(
    titleSlug: str = Path(..., description="Problem title slug"),
    service: ProblemService = Depends(get_problem_service)
):
    """
    Get statistics for a specific problem.
    
    This endpoint provides detailed statistics for a problem
    including likes, dislikes, and other metadata.
    
    Args:
        titleSlug: Problem title slug
        service: Injected ProblemService instance
        
    Returns:
        JSON response with problem statistics
        
    Raises:
        400: If titleSlug is invalid
        404: If problem is not found
        503: If LeetCode API is unavailable
    """
    try:
        logger.info(f"Fetching stats for problem: {titleSlug}")
        
        stats_data = await service.get_problem_stats(titleSlug)
        
        return ResponseMiddleware.success_response(
            data=stats_data,
            message=f"Problem statistics retrieved successfully for '{titleSlug}'"
        )
        
    except ValueError as e:
        logger.warning(f"Invalid titleSlug parameter: {titleSlug} - {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="MISSING_TITLE_SLUG",
            details=str(e),
            status_code=400
        )
    except LeetCodeAPIError as e:
        logger.error(f"LeetCode API error for problem stats {titleSlug}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="LEETCODE_API_ERROR",
            details=str(e),
            status_code=503
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching stats for {titleSlug}: {str(e)}")
        return ResponseMiddleware.error_response(
            error_key="INTERNAL_ERROR",
            details=str(e) if logger.isEnabledFor(logging.DEBUG) else None,
            status_code=500
        )


# Legacy endpoints for backward compatibility
@router.get("/selectProblem")
async def get_problem_by_slug_legacy(
    titleSlug: str = Query(..., description="Problem title slug"),
    service: ProblemService = Depends(get_problem_service)
):
    """
    Legacy endpoint for selecting a problem (backward compatibility).
    
    This endpoint maintains compatibility with the old API format.
    Redirects to the new select endpoint.
    
    Args:
        titleSlug: Problem title slug
        service: Injected ProblemService instance
        
    Returns:
        JSON response with problem data
    """
    logger.info(f"Legacy select problem endpoint accessed for: {titleSlug}")
    return await get_problem_by_slug(titleSlug, service)


@router.get("/problemList")
async def get_problems_list_legacy(
    categorySlug: str = Query("", description="Category slug"),
    limit: int = Query(50, ge=1, le=100, description="Number of problems to return"),
    skip: int = Query(0, ge=0, description="Number of problems to skip"),
    service: ProblemService = Depends(get_problem_service)
):
    """
    Legacy endpoint for problems list (backward compatibility).
    
    This endpoint maintains compatibility with the old API format.
    Redirects to the new problems endpoint.
    
    Args:
        categorySlug: Category slug
        limit: Maximum number of problems to return
        skip: Number of problems to skip
        service: Injected ProblemService instance
        
    Returns:
        JSON response with problems list data
    """
    logger.info(f"Legacy problems list endpoint accessed (category: {categorySlug})")
    return await get_problems_list(categorySlug, limit, skip, None, None, service)


@router.get("/dailyCodingChallengeV2")
async def get_daily_problem_legacy(
    service: ProblemService = Depends(get_problem_service)
):
    """
    Legacy endpoint for daily problem (backward compatibility).
    
    This endpoint maintains compatibility with the old API format.
    Redirects to the new daily problem endpoint.
    
    Args:
        service: Injected ProblemService instance
        
    Returns:
        JSON response with daily problem data
    """
    logger.info("Legacy daily problem endpoint accessed")
    return await get_daily_problem(service)