"""
User service for handling user-related business logic and data processing.
"""

from typing import Dict, Any, List, Optional

from app.clients.leetcode_client import LeetCodeGraphQLClient
from app.core.logging import logger
from app.formatters.user_formatter import UserDataFormatter
from app.models.user import UserData
from app.models.exceptions import (
    LeetCodeAPIError,
    UserNotFoundError,
    DataProcessingError
)
from app.queries.user_queries import (
    USER_PROFILE_QUERY,
    GET_USER_PROFILE_QUERY,
    RECENT_AC_SUBMISSIONS_QUERY,
    RECENT_SUBMISSIONS_QUERY,
    LANGUAGE_STATS_QUERY,
    SKILL_STATS_QUERY,
    USER_CONTEST_RANKING_QUERY,
    USER_PROFILE_CALENDAR_QUERY,
    USER_QUESTION_PROGRESS_QUERY
)


class UserService:
    """
    Service class for user-related operations.
    
    This service handles all user-related business logic, including fetching
    user profiles, badges, submissions, and statistics from LeetCode's API.
    """

    def __init__(self, client: Optional[LeetCodeGraphQLClient] = None):
        """
        Initialize the UserService.
        
        Args:
            client: Optional LeetCode GraphQL client. If not provided, creates a new one.
        """
        self.client = client or LeetCodeGraphQLClient()
        self.formatter = UserDataFormatter()

    async def get_user_profile(self, username: str) -> UserData:
        """
        Get comprehensive user profile data.
        
        Args:
            username: LeetCode username
            
        Returns:
            UserData: Complete user profile information
            
        Raises:
            LeetCodeAPIError: If the API request fails
            UserNotFoundError: If the user is not found
            DataProcessingError: If data transformation fails
        """
        if not username or not username.strip():
            raise ValueError("Username cannot be empty")

        try:
            logger.info(f"Fetching user profile for: {username}")
            
            query_result = await self.client.execute_query(
                USER_PROFILE_QUERY,
                {"username": username}
            )
            
            # Check if user exists
            if not query_result.get("matchedUser"):
                raise UserNotFoundError(username=username)
            
            # Wrap data transformation in try-catch
            try:
                user_data = self.formatter.format_user_data(query_result)
            except (KeyError, TypeError, AttributeError) as e:
                raise DataProcessingError(
                    message=f"Failed to process user profile data: {str(e)}",
                    data_type="user_profile",
                    operation="format_user_data",
                    context={"username": username}
                )
            
            logger.info(f"Successfully retrieved profile for user: {username}")
            
            return user_data
            
        except (UserNotFoundError, DataProcessingError):
            # Re-raise custom exceptions
            raise
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error for user {username}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching user profile for {username}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch user profile: {str(e)}")

    async def get_user_profile_simple(self, username: str) -> Dict[str, Any]:
        """
        Get simplified user profile data.
        
        Args:
            username: LeetCode username
            
        Returns:
            Dict containing basic user profile information
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the username is invalid or user not found
        """
        if not username or not username.strip():
            raise ValueError("Username cannot be empty")

        try:
            logger.info(f"Fetching simple user profile for: {username}")
            
            query_result = await self.client.execute_query(
                GET_USER_PROFILE_QUERY,
                {"username": username}
            )
            
            # Check if user exists
            if not query_result.get("matchedUser"):
                raise ValueError(f"User '{username}' not found")
            
            logger.info(f"Successfully retrieved simple profile for user: {username}")
            return query_result
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error for user {username}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching simple user profile for {username}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch user profile: {str(e)}")

    async def get_user_badges(self, username: str) -> Dict[str, Any]:
        """
        Get user badges information.
        
        Args:
            username: LeetCode username
            
        Returns:
            Dict containing user badges data
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the username is invalid or user not found
        """
        user_data = await self.get_user_profile(username)
        
        return {
            "badges": [badge.model_dump() for badge in user_data.badges],
            "activeBadge": user_data.active_badge.model_dump() if user_data.active_badge else None,
            "upcomingBadges": [badge.model_dump() for badge in user_data.upcoming_badges]
        }

    async def get_recent_submissions(
        self, 
        username: str, 
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get user's recent submissions.
        
        Args:
            username: LeetCode username
            limit: Maximum number of submissions to return (default: 20)
            
        Returns:
            List of recent submission data
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the username is invalid or user not found
        """
        if not username or not username.strip():
            raise ValueError("Username cannot be empty")
        
        if limit <= 0 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")

        try:
            logger.info(f"Fetching recent submissions for user: {username} (limit: {limit})")
            
            query_result = await self.client.execute_query(
                RECENT_SUBMISSIONS_QUERY,
                {"username": username, "limit": limit}
            )
            
            submissions = query_result.get("recentSubmissionList", [])
            formatted_submissions = self.formatter.format_recent_submissions(submissions)
            
            logger.info(f"Retrieved {len(formatted_submissions)} recent submissions for user: {username}")
            return formatted_submissions
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error for user {username} submissions: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching submissions for {username}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch recent submissions: {str(e)}")

    async def get_recent_ac_submissions(
        self, 
        username: str, 
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get user's recent accepted submissions.
        
        Args:
            username: LeetCode username
            limit: Maximum number of submissions to return (default: 20)
            
        Returns:
            List of recent accepted submission data
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the username is invalid or user not found
        """
        if not username or not username.strip():
            raise ValueError("Username cannot be empty")
        
        if limit <= 0 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")

        try:
            logger.info(f"Fetching recent AC submissions for user: {username} (limit: {limit})")
            
            query_result = await self.client.execute_query(
                RECENT_AC_SUBMISSIONS_QUERY,
                {"username": username, "limit": limit}
            )
            
            submissions = query_result.get("recentAcSubmissionList", [])
            formatted_submissions = self.formatter.format_recent_submissions(submissions)
            
            logger.info(f"Retrieved {len(formatted_submissions)} recent AC submissions for user: {username}")
            return formatted_submissions
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error for user {username} AC submissions: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching AC submissions for {username}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch recent AC submissions: {str(e)}")

    async def get_language_stats(self, username: str) -> Dict[str, Any]:
        """
        Get user's programming language statistics.
        
        Args:
            username: LeetCode username
            
        Returns:
            Dict containing language statistics
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the username is invalid or user not found
        """
        if not username or not username.strip():
            raise ValueError("Username cannot be empty")

        try:
            logger.info(f"Fetching language stats for user: {username}")
            
            query_result = await self.client.execute_query(
                LANGUAGE_STATS_QUERY,
                {"username": username}
            )
            
            # Check if user exists
            if not query_result.get("matchedUser"):
                raise ValueError(f"User '{username}' not found")
            
            formatted_stats = self.formatter.format_language_stats(query_result)
            logger.info(f"Retrieved language stats for user: {username}")
            
            return formatted_stats
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error for user {username} language stats: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching language stats for {username}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch language statistics: {str(e)}")

    async def get_skill_stats(self, username: str) -> Dict[str, Any]:
        """
        Get user's skill/topic statistics.
        
        Args:
            username: LeetCode username
            
        Returns:
            Dict containing skill statistics
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the username is invalid or user not found
        """
        if not username or not username.strip():
            raise ValueError("Username cannot be empty")

        try:
            logger.info(f"Fetching skill stats for user: {username}")
            
            query_result = await self.client.execute_query(
                SKILL_STATS_QUERY,
                {"username": username}
            )
            
            # Check if user exists
            if not query_result.get("matchedUser"):
                raise ValueError(f"User '{username}' not found")
            
            formatted_stats = self.formatter.format_skill_stats(query_result)
            logger.info(f"Retrieved skill stats for user: {username}")
            
            return formatted_stats
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error for user {username} skill stats: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching skill stats for {username}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch skill statistics: {str(e)}")

    async def get_contest_ranking(self, username: str) -> Dict[str, Any]:
        """
        Get user's contest ranking information.
        
        Args:
            username: LeetCode username
            
        Returns:
            Dict containing contest ranking data
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the username is invalid or user not found
        """
        if not username or not username.strip():
            raise ValueError("Username cannot be empty")

        try:
            logger.info(f"Fetching contest ranking for user: {username}")
            
            query_result = await self.client.execute_query(
                USER_CONTEST_RANKING_QUERY,
                {"username": username}
            )
            
            formatted_ranking = self.formatter.format_contest_ranking(query_result)
            logger.info(f"Retrieved contest ranking for user: {username}")
            
            return formatted_ranking
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error for user {username} contest ranking: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching contest ranking for {username}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch contest ranking: {str(e)}")

    async def get_user_calendar(self, username: str, year: int) -> Dict[str, Any]:
        """
        Get user's submission calendar for a specific year.
        
        Args:
            username: LeetCode username
            year: Year for the calendar data
            
        Returns:
            Dict containing calendar data
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the username is invalid or user not found
        """
        if not username or not username.strip():
            raise ValueError("Username cannot be empty")
        
        if year < 2000 or year > 2100:
            raise ValueError("Year must be between 2000 and 2100")

        try:
            logger.info(f"Fetching calendar for user: {username}, year: {year}")
            
            query_result = await self.client.execute_query(
                USER_PROFILE_CALENDAR_QUERY,
                {"username": username, "year": year}
            )
            
            # Check if user exists
            if not query_result.get("matchedUser"):
                raise ValueError(f"User '{username}' not found")
            
            calendar_data = query_result.get("matchedUser", {}).get("userCalendar", {})
            logger.info(f"Retrieved calendar data for user: {username}")
            
            return calendar_data
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error for user {username} calendar: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching calendar for {username}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch user calendar: {str(e)}")

    async def get_question_progress(self, username: str) -> Dict[str, Any]:
        """
        Get user's question progress statistics.
        
        Args:
            username: LeetCode username
            
        Returns:
            Dict containing question progress data
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the username is invalid or user not found
        """
        if not username or not username.strip():
            raise ValueError("Username cannot be empty")

        try:
            logger.info(f"Fetching question progress for user: {username}")
            
            query_result = await self.client.execute_query(
                USER_QUESTION_PROGRESS_QUERY,
                {"username": username}
            )
            
            progress_data = query_result.get("userProfileUserQuestionProgressV2", {})
            if not progress_data:
                raise ValueError(f"User '{username}' not found or no progress data available")
            
            logger.info(f"Retrieved question progress for user: {username}")
            return progress_data
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error for user {username} question progress: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching question progress for {username}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch question progress: {str(e)}")