"""
Problem service for handling problem-related business logic and data processing.
"""

import logging
from typing import Dict, Any, List, Optional

from app.clients.leetcode_client import LeetCodeGraphQLClient
from app.formatters.problem_formatter import ProblemDataFormatter
from app.models.problem import Problem, DailyProblem
from app.models.exceptions import LeetCodeAPIError
from app.queries.problem_queries import (
    DAILY_PROBLEM_QUERY,
    PROBLEM_LIST_QUERY,
    SELECT_PROBLEM_QUERY,
    OFFICIAL_SOLUTION_QUERY
)

logger = logging.getLogger(__name__)


class ProblemService:
    """
    Service class for problem-related operations.
    
    This service handles all problem-related business logic, including fetching
    daily problems, problem lists, individual problems, and official solutions
    from LeetCode's API.
    """

    def __init__(self, client: Optional[LeetCodeGraphQLClient] = None):
        """
        Initialize the ProblemService.
        
        Args:
            client: Optional LeetCode GraphQL client. If not provided, creates a new one.
        """
        self.client = client or LeetCodeGraphQLClient()
        self.formatter = ProblemDataFormatter()

    async def get_daily_problem(self) -> DailyProblem:
        """
        Get the current daily coding challenge problem.
        
        Returns:
            DailyProblem: The current daily problem with complete information
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If no daily problem is available
        """
        try:
            logger.info("Fetching daily problem")
            
            query_result = await self.client.execute_query(DAILY_PROBLEM_QUERY)
            
            # Check if daily problem exists
            if not query_result.get("activeDailyCodingChallengeQuestion"):
                raise ValueError("No daily problem available")
            
            daily_problem = self.formatter.format_daily_problem(query_result)
            logger.info(f"Successfully retrieved daily problem: {daily_problem.question.title}")
            
            return daily_problem
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error fetching daily problem: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching daily problem: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch daily problem: {str(e)}")

    async def get_problem_by_slug(self, title_slug: str) -> Problem:
        """
        Get a specific problem by its title slug.
        
        Args:
            title_slug: The problem's title slug (e.g., "two-sum")
            
        Returns:
            Problem: Complete problem information
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the title_slug is invalid or problem not found
        """
        if not title_slug or not title_slug.strip():
            raise ValueError("Title slug cannot be empty")

        try:
            logger.info(f"Fetching problem by slug: {title_slug}")
            
            query_result = await self.client.execute_query(
                SELECT_PROBLEM_QUERY,
                {"titleSlug": title_slug}
            )
            
            # Check if problem exists
            if not query_result.get("question"):
                raise ValueError(f"Problem with slug '{title_slug}' not found")
            
            problem = self.formatter.format_problem(query_result)
            logger.info(f"Successfully retrieved problem: {problem.title}")
            
            return problem
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error for problem {title_slug}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching problem {title_slug}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch problem: {str(e)}")

    async def get_problems_list(
        self,
        category_slug: str = "",
        limit: int = 50,
        skip: int = 0,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Get a list of problems with optional filtering.
        
        Args:
            category_slug: Category to filter by (e.g., "algorithms", "database")
            limit: Maximum number of problems to return (default: 50, max: 100)
            skip: Number of problems to skip for pagination (default: 0)
            filters: Optional filters for difficulty, tags, etc.
            
        Returns:
            Dict containing total count and list of problems
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If parameters are invalid
        """
        # Validate parameters
        if limit <= 0 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")
        
        if skip < 0:
            raise ValueError("Skip must be non-negative")

        try:
            logger.info(f"Fetching problems list (category: {category_slug}, limit: {limit}, skip: {skip})")
            
            variables = {
                "categorySlug": category_slug,
                "limit": limit,
                "skip": skip
            }
            
            if filters:
                variables["filters"] = filters
            
            query_result = await self.client.execute_query(
                PROBLEM_LIST_QUERY,
                variables
            )
            
            formatted_problems = self.formatter.format_problem_list(query_result)
            logger.info(f"Retrieved {len(formatted_problems.get('questions', []))} problems")
            
            return formatted_problems
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error fetching problems list: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching problems list: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch problems list: {str(e)}")

    async def get_problems_by_difficulty(
        self,
        difficulty: str,
        limit: int = 50,
        skip: int = 0
    ) -> Dict[str, Any]:
        """
        Get problems filtered by difficulty level.
        
        Args:
            difficulty: Difficulty level ("Easy", "Medium", "Hard")
            limit: Maximum number of problems to return (default: 50)
            skip: Number of problems to skip for pagination (default: 0)
            
        Returns:
            Dict containing total count and list of problems
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If parameters are invalid
        """
        valid_difficulties = ["Easy", "Medium", "Hard"]
        if difficulty not in valid_difficulties:
            raise ValueError(f"Difficulty must be one of: {', '.join(valid_difficulties)}")

        filters = {
            "difficulty": difficulty.upper()
        }
        
        return await self.get_problems_list(
            category_slug="algorithms",
            limit=limit,
            skip=skip,
            filters=filters
        )

    async def get_problems_by_tags(
        self,
        tags: List[str],
        limit: int = 50,
        skip: int = 0
    ) -> Dict[str, Any]:
        """
        Get problems filtered by topic tags.
        
        Args:
            tags: List of topic tag slugs to filter by
            limit: Maximum number of problems to return (default: 50)
            skip: Number of problems to skip for pagination (default: 0)
            
        Returns:
            Dict containing total count and list of problems
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If parameters are invalid
        """
        if not tags or not isinstance(tags, list):
            raise ValueError("Tags must be a non-empty list")

        filters = {
            "tags": tags
        }
        
        return await self.get_problems_list(
            category_slug="algorithms",
            limit=limit,
            skip=skip,
            filters=filters
        )

    async def get_official_solution(self, title_slug: str) -> Dict[str, Any]:
        """
        Get the official solution for a specific problem.
        
        Args:
            title_slug: The problem's title slug
            
        Returns:
            Dict containing official solution information
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the title_slug is invalid or solution not found
        """
        if not title_slug or not title_slug.strip():
            raise ValueError("Title slug cannot be empty")

        try:
            logger.info(f"Fetching official solution for problem: {title_slug}")
            
            query_result = await self.client.execute_query(
                OFFICIAL_SOLUTION_QUERY,
                {"titleSlug": title_slug}
            )
            
            # Check if problem exists
            if not query_result.get("question"):
                raise ValueError(f"Problem with slug '{title_slug}' not found")
            
            formatted_solution = self.formatter.format_official_solution(query_result)
            
            # Check if solution exists
            if not formatted_solution.get("solution"):
                raise ValueError(f"No official solution available for problem '{title_slug}'")
            
            logger.info(f"Successfully retrieved official solution for: {title_slug}")
            return formatted_solution
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error for solution {title_slug}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching solution {title_slug}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch official solution: {str(e)}")

    async def search_problems(
        self,
        query: str,
        limit: int = 50,
        skip: int = 0
    ) -> Dict[str, Any]:
        """
        Search problems by title or content.
        
        Args:
            query: Search query string
            limit: Maximum number of problems to return (default: 50)
            skip: Number of problems to skip for pagination (default: 0)
            
        Returns:
            Dict containing total count and list of matching problems
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If parameters are invalid
        """
        if not query or not query.strip():
            raise ValueError("Search query cannot be empty")

        filters = {
            "searchKeywords": query.strip()
        }
        
        return await self.get_problems_list(
            category_slug="algorithms",
            limit=limit,
            skip=skip,
            filters=filters
        )

    async def get_problem_stats(self, title_slug: str) -> Dict[str, Any]:
        """
        Get statistics for a specific problem.
        
        Args:
            title_slug: The problem's title slug
            
        Returns:
            Dict containing problem statistics
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the title_slug is invalid or problem not found
        """
        problem = await self.get_problem_by_slug(title_slug)
        
        # Extract and format statistics from the problem data
        stats = {
            "questionId": problem.question_id,
            "questionFrontendId": problem.question_frontend_id,
            "title": problem.title,
            "titleSlug": problem.title_slug,
            "difficulty": problem.difficulty,
            "likes": problem.likes,
            "dislikes": problem.dislikes,
            "isPaidOnly": problem.is_paid_only,
            "topicTagsCount": len(problem.topic_tags),
            "codeSnippetsCount": len(problem.code_snippets),
            "hintsCount": len(problem.hints),
            "similarQuestionsCount": len(problem.similar_questions)
        }
        
        return stats

    async def get_random_problem(
        self,
        difficulty: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> Problem:
        """
        Get a random problem, optionally filtered by difficulty and/or tags.
        
        Args:
            difficulty: Optional difficulty filter ("Easy", "Medium", "Hard")
            tags: Optional list of topic tag slugs to filter by
            
        Returns:
            Problem: A randomly selected problem
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If no problems match the criteria
        """
        import random
        
        # Build filters
        filters = {}
        if difficulty:
            valid_difficulties = ["Easy", "Medium", "Hard"]
            if difficulty not in valid_difficulties:
                raise ValueError(f"Difficulty must be one of: {', '.join(valid_difficulties)}")
            filters["difficulty"] = difficulty.upper()
        
        if tags:
            if not isinstance(tags, list):
                raise ValueError("Tags must be a list")
            filters["tags"] = tags
        
        try:
            # Get a larger sample to choose from
            problems_data = await self.get_problems_list(
                category_slug="algorithms",
                limit=100,
                skip=0,
                filters=filters if filters else None
            )
            
            questions = problems_data.get("questions", [])
            if not questions:
                raise ValueError("No problems found matching the specified criteria")
            
            # Select a random problem
            random_question = random.choice(questions)
            title_slug = random_question.get("titleSlug")
            
            if not title_slug:
                raise ValueError("Selected problem has no title slug")
            
            # Fetch the complete problem details
            return await self.get_problem_by_slug(title_slug)
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error getting random problem: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error getting random problem: {str(e)}")
            raise LeetCodeAPIError(f"Failed to get random problem: {str(e)}")