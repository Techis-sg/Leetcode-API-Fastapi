"""
Contest data formatter for transforming raw LeetCode API responses into structured Contest models.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from app.models.contest import Contest, ContestRanking, ContestHistory


class ContestDataFormatter:
    """Formatter for contest-related data from LeetCode GraphQL API."""

    def format_all_contests(self, raw_data: Dict[str, Any]) -> List[Contest]:
        """
        Transform raw LeetCode contests data into Contest models.
        
        Args:
            raw_data: Raw response from LeetCode GraphQL API
            
        Returns:
            List[Contest]: List of formatted contest models
        """
        contests_data = raw_data.get("allContests", [])
        contests = []
        
        for contest_data in contests_data:
            contest = self._format_contest(contest_data)
            contests.append(contest)
            
        return contests

    def _format_contest(self, contest_data: Dict[str, Any]) -> Contest:
        """Format a single contest from contest data."""
        # Handle None or non-dict contest data
        if not isinstance(contest_data, dict):
            contest_data = {}
            
        # Safely extract and convert values
        def safe_int_convert(value, default=0):
            if isinstance(value, (int, float)):
                return int(value)
            if isinstance(value, str):
                if value == "":
                    return default
                try:
                    return int(value)
                except ValueError:
                    return default
            return default
            
        def safe_bool_convert(value, default=False):
            if isinstance(value, bool):
                return value
            if isinstance(value, str):
                return value.lower() in ('true', '1', 'yes')
            if isinstance(value, (int, float)):
                return bool(value)
            return default
        
        # Extract basic contest information with safe conversions
        contest_id = safe_int_convert(contest_data.get("contestId"))
        title = str(contest_data.get("title", ""))
        title_slug = str(contest_data.get("titleSlug", ""))
        duration = safe_int_convert(contest_data.get("duration"))
        is_virtual = safe_bool_convert(contest_data.get("isVirtual"))
        is_private = safe_bool_convert(contest_data.get("isPrivate"))
        description = contest_data.get("description")
        card_img = contest_data.get("cardImg")

        # Parse start time
        start_time = self._parse_timestamp(contest_data.get("startTime"))
        
        # Parse origin start time if available
        origin_start_time = None
        if contest_data.get("originStartTime"):
            origin_start_time = self._parse_timestamp(contest_data.get("originStartTime"))

        return Contest(
            contest_id=contest_id,
            title=title,
            title_slug=title_slug,
            start_time=start_time,
            duration=duration,
            is_virtual=is_virtual,
            is_private=is_private,
            description=description,
            card_img=card_img,
            origin_start_time=origin_start_time
        )

    def _parse_timestamp(self, timestamp: Any) -> datetime:
        """
        Parse timestamp from various formats.
        
        Args:
            timestamp: Timestamp in various formats (int, str, etc.)
            
        Returns:
            datetime: Parsed datetime object
        """
        if not timestamp:
            return datetime.now()
            
        try:
            # If it's already a datetime object
            if isinstance(timestamp, datetime):
                return timestamp
                
            # If it's a Unix timestamp (int or string)
            if isinstance(timestamp, (int, float)):
                return datetime.fromtimestamp(timestamp)
                
            # If it's a string representation of Unix timestamp
            if isinstance(timestamp, str) and timestamp.isdigit():
                return datetime.fromtimestamp(int(timestamp))
                
            # If it's an ISO format string
            if isinstance(timestamp, str):
                # Try parsing ISO format
                try:
                    return datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                except ValueError:
                    pass
                    
                # Try parsing other common formats
                for fmt in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"]:
                    try:
                        return datetime.strptime(timestamp, fmt)
                    except ValueError:
                        continue
                        
        except (ValueError, TypeError, OSError):
            pass
            
        # If all parsing fails, return current time
        return datetime.now()

    def format_contest_ranking(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format user contest ranking data.
        
        Args:
            raw_data: Raw response from LeetCode GraphQL API
            
        Returns:
            Formatted contest ranking data
        """
        ranking_info = raw_data.get("userContestRanking", {})
        ranking_history = raw_data.get("userContestRankingHistory", [])
        
        # Format current ranking information
        formatted_ranking = {
            "attendedContestsCount": ranking_info.get("attendedContestsCount", 0),
            "rating": ranking_info.get("rating"),
            "globalRanking": ranking_info.get("globalRanking"),
            "totalParticipants": ranking_info.get("totalParticipants"),
            "topPercentage": ranking_info.get("topPercentage"),
            "badge": ranking_info.get("badge")
        }
        
        # Format contest history
        formatted_history = []
        for history_item in ranking_history:
            contest_data = history_item.get("contest", {})
            
            formatted_history_item = {
                "attended": history_item.get("attended", False),
                "rating": history_item.get("rating"),
                "ranking": history_item.get("ranking"),
                "trendDirection": history_item.get("trendDirection"),
                "problemsSolved": history_item.get("problemsSolved", 0),
                "totalProblems": history_item.get("totalProblems", 0),
                "finishTimeInSeconds": history_item.get("finishTimeInSeconds"),
                "contest": {
                    "title": contest_data.get("title", ""),
                    "startTime": contest_data.get("startTime")
                }
            }
            formatted_history.append(formatted_history_item)
            
        return {
            "userContestRanking": formatted_ranking,
            "userContestRankingHistory": formatted_history
        }

    def format_contest_history(self, raw_data: Dict[str, Any]) -> List[ContestHistory]:
        """
        Transform raw contest history data into ContestHistory models.
        
        Args:
            raw_data: Raw response from LeetCode GraphQL API
            
        Returns:
            List[ContestHistory]: List of formatted contest history models
        """
        history_data = raw_data.get("userContestRankingHistory", [])
        contest_histories = []
        
        for history_item in history_data:
            contest_data = history_item.get("contest", {})
            
            # Create Contest object
            contest = Contest(
                contest_id=0,  # Not provided in history data
                title=contest_data.get("title", ""),
                title_slug="",  # Not provided in history data
                start_time=self._parse_timestamp(contest_data.get("startTime")),
                duration=0,  # Not provided in history data
                is_virtual=False,  # Not provided in history data
                is_private=False  # Not provided in history data
            )
            
            # Create ContestRanking object if ranking data exists
            ranking = None
            if history_item.get("ranking"):
                ranking = ContestRanking(
                    user_slug="",  # Not provided in history data
                    username="",  # Not provided in history data
                    user_avatar="",  # Not provided in history data
                    rank=history_item.get("ranking", 0),
                    score=0,  # Not provided in history data
                    finish_time=history_item.get("finishTimeInSeconds", 0),
                    problem_solved_count=history_item.get("problemsSolved", 0),
                    total_time=history_item.get("finishTimeInSeconds", 0)
                )
            
            # Create ContestHistory object
            contest_history = ContestHistory(
                contest=contest,
                ranking=ranking,
                problems_solved=history_item.get("problemsSolved", 0),
                total_problems=history_item.get("totalProblems", 0),
                rating=history_item.get("rating"),
                rating_change=0,  # Would need to calculate from previous rating
                attended=history_item.get("attended", False)
            )
            
            contest_histories.append(contest_history)
            
        return contest_histories

    def format_contest_details(self, contest_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format detailed contest information.
        
        Args:
            contest_data: Raw contest data from LeetCode API
            
        Returns:
            Formatted contest details
        """
        return {
            "title": contest_data.get("title", ""),
            "titleSlug": contest_data.get("titleSlug", ""),
            "startTime": contest_data.get("startTime"),
            "duration": contest_data.get("duration", 0),
            "originStartTime": contest_data.get("originStartTime"),
            "isVirtual": contest_data.get("isVirtual", False),
            "isPrivate": contest_data.get("isPrivate", False),
            "containsPremium": contest_data.get("containsPremium", False),
            "description": contest_data.get("description"),
            "cardImg": contest_data.get("cardImg")
        }

    def format_upcoming_contests(self, raw_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Format upcoming contests data.
        
        Args:
            raw_data: Raw response from LeetCode GraphQL API
            
        Returns:
            List of formatted upcoming contest data
        """
        contests_data = raw_data.get("allContests", [])
        current_time = datetime.now()
        
        upcoming_contests = []
        for contest_data in contests_data:
            start_time = self._parse_timestamp(contest_data.get("startTime"))
            
            # Only include contests that haven't started yet
            if start_time > current_time:
                formatted_contest = self.format_contest_details(contest_data)
                upcoming_contests.append(formatted_contest)
                
        # Sort by start time
        upcoming_contests.sort(key=lambda x: self._parse_timestamp(x.get("startTime")))
        
        return upcoming_contests

    def format_contest_participants(self, participants_data: List[Dict[str, Any]]) -> List[ContestRanking]:
        """
        Format contest participants/ranking data.
        
        Args:
            participants_data: List of participant data from LeetCode API
            
        Returns:
            List[ContestRanking]: List of formatted contest ranking models
        """
        rankings = []
        
        for participant in participants_data:
            ranking = ContestRanking(
                user_slug=participant.get("userSlug", ""),
                username=participant.get("username", ""),
                real_name=participant.get("realName"),
                user_avatar=participant.get("userAvatar", ""),
                country_code=participant.get("countryCode"),
                country_name=participant.get("countryName"),
                rank=participant.get("rank", 0),
                score=participant.get("score", 0),
                finish_time=participant.get("finishTime", 0),
                problem_solved_count=participant.get("problemSolvedCount", 0),
                total_time=participant.get("totalTime", 0),
                data_region=participant.get("dataRegion")
            )
            rankings.append(ranking)
            
        return rankings