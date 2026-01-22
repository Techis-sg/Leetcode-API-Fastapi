"""
Contest service for handling contest-related business logic and data processing.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta

from app.clients.leetcode_client import LeetCodeGraphQLClient
from app.formatters.contest_formatter import ContestDataFormatter
from app.models.contest import Contest, ContestHistory
from app.models.exceptions import LeetCodeAPIError
from app.queries.contest_queries import (
    ALL_CONTESTS_QUERY,
    USER_CONTEST_RANKING_QUERY
)

logger = logging.getLogger(__name__)


class ContestService:
    """
    Service class for contest-related operations.
    
    This service handles all contest-related business logic, including fetching
    contest lists, contest details, and user contest rankings from LeetCode's API.
    """

    def __init__(self, client: Optional[LeetCodeGraphQLClient] = None):
        """
        Initialize the ContestService.
        
        Args:
            client: Optional LeetCode GraphQL client. If not provided, creates a new one.
        """
        self.client = client or LeetCodeGraphQLClient()
        self.formatter = ContestDataFormatter()

    async def get_all_contests(self) -> List[Contest]:
        """
        Get all available contests from LeetCode.
        
        Returns:
            List[Contest]: List of all contests
            
        Raises:
            LeetCodeAPIError: If the API request fails
        """
        try:
            logger.info("Fetching all contests")
            
            query_result = await self.client.execute_query(ALL_CONTESTS_QUERY)
            
            contests = self.formatter.format_all_contests(query_result)
            logger.info(f"Successfully retrieved {len(contests)} contests")
            
            return contests
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error fetching all contests: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching all contests: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch contests: {str(e)}")

    async def get_upcoming_contests(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get upcoming contests that haven't started yet.
        
        Args:
            limit: Optional limit on number of contests to return
            
        Returns:
            List of upcoming contest data
            
        Raises:
            LeetCodeAPIError: If the API request fails
        """
        try:
            logger.info("Fetching upcoming contests")
            
            query_result = await self.client.execute_query(ALL_CONTESTS_QUERY)
            
            upcoming_contests = self.formatter.format_upcoming_contests(query_result)
            
            if limit and limit > 0:
                upcoming_contests = upcoming_contests[:limit]
            
            logger.info(f"Successfully retrieved {len(upcoming_contests)} upcoming contests")
            return upcoming_contests
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error fetching upcoming contests: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching upcoming contests: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch upcoming contests: {str(e)}")

    async def get_past_contests(
        self,
        limit: Optional[int] = None,
        days_back: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Get past contests that have already finished.
        
        Args:
            limit: Optional limit on number of contests to return
            days_back: Number of days to look back for past contests (default: 30)
            
        Returns:
            List of past contest data
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If parameters are invalid
        """
        if days_back <= 0:
            raise ValueError("Days back must be positive")

        try:
            logger.info(f"Fetching past contests (last {days_back} days)")
            
            query_result = await self.client.execute_query(ALL_CONTESTS_QUERY)
            
            contests_data = query_result.get("allContests", [])
            current_time = datetime.now()
            cutoff_time = current_time - timedelta(days=days_back)
            
            past_contests = []
            for contest_data in contests_data:
                start_time = self.formatter._parse_timestamp(contest_data.get("startTime"))
                duration = contest_data.get("duration", 0)
                end_time = start_time + timedelta(seconds=duration)
                
                # Include contests that have ended and are within the time range
                if end_time < current_time and start_time >= cutoff_time:
                    formatted_contest = self.formatter.format_contest_details(contest_data)
                    past_contests.append(formatted_contest)
            
            # Sort by start time (most recent first)
            past_contests.sort(
                key=lambda x: self.formatter._parse_timestamp(x.get("startTime")),
                reverse=True
            )
            
            if limit and limit > 0:
                past_contests = past_contests[:limit]
            
            logger.info(f"Successfully retrieved {len(past_contests)} past contests")
            return past_contests
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error fetching past contests: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching past contests: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch past contests: {str(e)}")

    async def get_contest_by_slug(self, title_slug: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific contest by its title slug.
        
        Args:
            title_slug: The contest's title slug
            
        Returns:
            Contest data if found, None otherwise
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the title_slug is invalid
        """
        if not title_slug or not title_slug.strip():
            raise ValueError("Title slug cannot be empty")

        try:
            logger.info(f"Fetching contest by slug: {title_slug}")
            
            query_result = await self.client.execute_query(ALL_CONTESTS_QUERY)
            
            contests_data = query_result.get("allContests", [])
            
            for contest_data in contests_data:
                if contest_data.get("titleSlug") == title_slug:
                    formatted_contest = self.formatter.format_contest_details(contest_data)
                    logger.info(f"Found contest: {formatted_contest.get('title')}")
                    return formatted_contest
            
            logger.info(f"Contest with slug '{title_slug}' not found")
            return None
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error fetching contest {title_slug}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching contest {title_slug}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch contest: {str(e)}")

    async def get_user_contest_ranking(self, username: str) -> Dict[str, Any]:
        """
        Get user's contest ranking and history.
        
        Args:
            username: LeetCode username
            
        Returns:
            Dict containing user's contest ranking and history
            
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

    async def get_user_contest_history(self, username: str) -> List[ContestHistory]:
        """
        Get user's contest participation history.
        
        Args:
            username: LeetCode username
            
        Returns:
            List[ContestHistory]: List of user's contest history
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the username is invalid or user not found
        """
        if not username or not username.strip():
            raise ValueError("Username cannot be empty")

        try:
            logger.info(f"Fetching contest history for user: {username}")
            
            query_result = await self.client.execute_query(
                USER_CONTEST_RANKING_QUERY,
                {"username": username}
            )
            
            contest_histories = self.formatter.format_contest_history(query_result)
            logger.info(f"Retrieved {len(contest_histories)} contest history entries for user: {username}")
            
            return contest_histories
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error for user {username} contest history: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching contest history for {username}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch contest history: {str(e)}")

    async def get_contest_statistics(self) -> Dict[str, Any]:
        """
        Get general contest statistics.
        
        Returns:
            Dict containing contest statistics
            
        Raises:
            LeetCodeAPIError: If the API request fails
        """
        try:
            logger.info("Fetching contest statistics")
            
            contests = await self.get_all_contests()
            current_time = datetime.now()
            
            total_contests = len(contests)
            upcoming_count = 0
            past_count = 0
            virtual_count = 0
            private_count = 0
            
            for contest in contests:
                if contest.start_time > current_time:
                    upcoming_count += 1
                else:
                    past_count += 1
                
                if contest.is_virtual:
                    virtual_count += 1
                
                if contest.is_private:
                    private_count += 1
            
            statistics = {
                "totalContests": total_contests,
                "upcomingContests": upcoming_count,
                "pastContests": past_count,
                "virtualContests": virtual_count,
                "privateContests": private_count,
                "publicContests": total_contests - private_count
            }
            
            logger.info("Successfully calculated contest statistics")
            return statistics
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error fetching contest statistics: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching contest statistics: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch contest statistics: {str(e)}")

    async def search_contests(
        self,
        query: str,
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Search contests by title.
        
        Args:
            query: Search query string
            limit: Optional limit on number of results
            
        Returns:
            List of matching contest data
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the query is invalid
        """
        if not query or not query.strip():
            raise ValueError("Search query cannot be empty")

        try:
            logger.info(f"Searching contests with query: {query}")
            
            query_result = await self.client.execute_query(ALL_CONTESTS_QUERY)
            
            contests_data = query_result.get("allContests", [])
            query_lower = query.strip().lower()
            
            matching_contests = []
            for contest_data in contests_data:
                title = contest_data.get("title", "").lower()
                title_slug = contest_data.get("titleSlug", "").lower()
                
                if query_lower in title or query_lower in title_slug:
                    formatted_contest = self.formatter.format_contest_details(contest_data)
                    matching_contests.append(formatted_contest)
            
            # Sort by start time (most recent first)
            matching_contests.sort(
                key=lambda x: self.formatter._parse_timestamp(x.get("startTime")),
                reverse=True
            )
            
            if limit and limit > 0:
                matching_contests = matching_contests[:limit]
            
            logger.info(f"Found {len(matching_contests)} contests matching query: {query}")
            return matching_contests
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error searching contests: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error searching contests: {str(e)}")
            raise LeetCodeAPIError(f"Failed to search contests: {str(e)}")

    async def get_contests_by_year(self, year: int) -> List[Dict[str, Any]]:
        """
        Get contests from a specific year.
        
        Args:
            year: Year to filter contests by
            
        Returns:
            List of contest data from the specified year
            
        Raises:
            LeetCodeAPIError: If the API request fails
            ValueError: If the year is invalid
        """
        current_year = datetime.now().year
        if year < 2010 or year > current_year + 1:
            raise ValueError(f"Year must be between 2010 and {current_year + 1}")

        try:
            logger.info(f"Fetching contests for year: {year}")
            
            query_result = await self.client.execute_query(ALL_CONTESTS_QUERY)
            
            contests_data = query_result.get("allContests", [])
            
            year_contests = []
            for contest_data in contests_data:
                start_time = self.formatter._parse_timestamp(contest_data.get("startTime"))
                
                if start_time.year == year:
                    formatted_contest = self.formatter.format_contest_details(contest_data)
                    year_contests.append(formatted_contest)
            
            # Sort by start time
            year_contests.sort(
                key=lambda x: self.formatter._parse_timestamp(x.get("startTime"))
            )
            
            logger.info(f"Found {len(year_contests)} contests for year {year}")
            return year_contests
            
        except LeetCodeAPIError as e:
            logger.error(f"LeetCode API error fetching contests for year {year}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching contests for year {year}: {str(e)}")
            raise LeetCodeAPIError(f"Failed to fetch contests for year {year}: {str(e)}")