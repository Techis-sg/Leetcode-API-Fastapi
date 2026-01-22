"""
Dependency injection for FastAPI application.
"""

from functools import lru_cache

from app.clients.leetcode_client import LeetCodeGraphQLClient
from app.services.user_service import UserService
from app.services.problem_service import ProblemService
from app.services.contest_service import ContestService


@lru_cache()
def get_leetcode_client() -> LeetCodeGraphQLClient:
    """
    Get a singleton instance of the LeetCode GraphQL client.
    
    Returns:
        LeetCodeGraphQLClient: Configured LeetCode client
    """
    return LeetCodeGraphQLClient()


def get_user_service() -> UserService:
    """
    Get a UserService instance with injected dependencies.
    
    Returns:
        UserService: Configured user service
    """
    client = get_leetcode_client()
    return UserService(client=client)


def get_problem_service() -> ProblemService:
    """
    Get a ProblemService instance with injected dependencies.
    
    Returns:
        ProblemService: Configured problem service
    """
    client = get_leetcode_client()
    return ProblemService(client=client)


def get_contest_service() -> ContestService:
    """
    Get a ContestService instance with injected dependencies.
    
    Returns:
        ContestService: Configured contest service
    """
    client = get_leetcode_client()
    return ContestService(client=client)