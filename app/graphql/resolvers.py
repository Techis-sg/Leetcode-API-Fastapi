"""
GraphQL resolvers for LeetCode API.
"""

import logging
from typing import List, Optional, Dict, Any

from app.services.user_service import UserService
from app.services.problem_service import ProblemService
from app.services.contest_service import ContestService
from app.models.exceptions import LeetCodeAPIError
from app.graphql.types import GraphQLTypeConverter
from app.graphql.schema import (
    User, Badge, Submission, LanguageStats, SkillStats, ContestRanking, ContestHistory, CalendarData,
    DailyProblem, Problem, ProblemList, OfficialSolution,
    Contest,
    UserSubmissionFilters, PaginationInput, ProblemFilters, ContestFilters, DifficultyLevel
)

logger = logging.getLogger(__name__)


class GraphQLResolvers:
    """GraphQL resolver implementations."""

    def __init__(self):
        """Initialize resolvers with service instances."""
        self.user_service = UserService()
        self.problem_service = ProblemService()
        self.contest_service = ContestService()
        self.converter = GraphQLTypeConverter()

    # ============================================================================
    # User Resolvers
    # ============================================================================

    async def resolve_user(self, username: str) -> Optional[User]:
        """Get user profile by username."""
        try:
            user_data = await self.user_service.get_user_profile(username)
            return self.converter.user_to_graphql(user_data)
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching user {username}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching user {username}: {str(e)}")
            return None

    async def resolve_user_badges(self, username: str) -> List[Badge]:
        """Get user badges by username."""
        try:
            badges_data = await self.user_service.get_user_badges(username)
            badges = []
            for badge_dict in badges_data.get("badges", []):
                badge = Badge(
                    name=badge_dict.get("name", ""),
                    icon=badge_dict.get("icon", ""),
                    display_name=badge_dict.get("displayName"),
                    creation_date=badge_dict.get("creationDate")
                )
                badges.append(badge)
            return badges
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching badges for user {username}: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching badges for user {username}: {str(e)}")
            return []

    async def resolve_user_submissions(
        self, 
        username: str, 
        filters: Optional[UserSubmissionFilters] = None
    ) -> List[Submission]:
        """Get user's recent submissions."""
        try:
            limit = filters.limit if filters else 20
            submissions_data = await self.user_service.get_recent_submissions(username, limit)
            
            submissions = []
            for submission_dict in submissions_data:
                submission = self.converter.submission_dict_to_graphql(submission_dict)
                submissions.append(submission)
            
            return submissions
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching submissions for user {username}: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching submissions for user {username}: {str(e)}")
            return []

    async def resolve_user_ac_submissions(
        self, 
        username: str, 
        filters: Optional[UserSubmissionFilters] = None
    ) -> List[Submission]:
        """Get user's recent accepted submissions."""
        try:
            limit = filters.limit if filters else 20
            submissions_data = await self.user_service.get_recent_ac_submissions(username, limit)
            
            submissions = []
            for submission_dict in submissions_data:
                submission = self.converter.submission_dict_to_graphql(submission_dict)
                submissions.append(submission)
            
            return submissions
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching AC submissions for user {username}: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching AC submissions for user {username}: {str(e)}")
            return []

    async def resolve_user_language_stats(self, username: str) -> List[LanguageStats]:
        """Get user's programming language statistics."""
        try:
            stats_data = await self.user_service.get_language_stats(username)
            
            language_stats = []
            for lang_data in stats_data.get("languageStats", []):
                stats = self.converter.language_stats_dict_to_graphql(lang_data)
                language_stats.append(stats)
            
            return language_stats
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching language stats for user {username}: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching language stats for user {username}: {str(e)}")
            return []

    async def resolve_user_skill_stats(self, username: str) -> List[SkillStats]:
        """Get user's skill/topic statistics."""
        try:
            stats_data = await self.user_service.get_skill_stats(username)
            
            skill_stats = []
            for skill_data in stats_data.get("skillStats", []):
                stats = self.converter.skill_stats_dict_to_graphql(skill_data)
                skill_stats.append(stats)
            
            return skill_stats
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching skill stats for user {username}: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching skill stats for user {username}: {str(e)}")
            return []

    async def resolve_user_contest_ranking(self, username: str) -> Optional[ContestRanking]:
        """Get user's contest ranking information."""
        try:
            ranking_data = await self.user_service.get_contest_ranking(username)
            
            if not ranking_data:
                return None
            
            return ContestRanking(
                user_slug=ranking_data.get("userSlug", ""),
                username=ranking_data.get("username", ""),
                real_name=ranking_data.get("realName"),
                user_avatar=ranking_data.get("userAvatar", ""),
                country_code=ranking_data.get("countryCode"),
                country_name=ranking_data.get("countryName"),
                rank=ranking_data.get("globalRanking", 0),
                score=ranking_data.get("rating", 0),
                finish_time=0,  # Not available in this endpoint
                problem_solved_count=ranking_data.get("attendedContestsCount", 0),
                total_time=0,  # Not available in this endpoint
                data_region=ranking_data.get("dataRegion")
            )
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching contest ranking for user {username}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching contest ranking for user {username}: {str(e)}")
            return None

    async def resolve_user_contest_history(self, username: str) -> List[ContestHistory]:
        """Get user's contest participation history."""
        try:
            history_data = await self.contest_service.get_user_contest_history(username)
            return [self.converter.contest_history_to_graphql(history) for history in history_data]
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching contest history for user {username}: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching contest history for user {username}: {str(e)}")
            return []

    async def resolve_user_calendar(self, username: str, year: int) -> Optional[CalendarData]:
        """Get user's submission calendar for a specific year."""
        try:
            calendar_data = await self.user_service.get_user_calendar(username, year)
            return self.converter.calendar_dict_to_graphql(calendar_data)
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching calendar for user {username}, year {year}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching calendar for user {username}, year {year}: {str(e)}")
            return None

    # ============================================================================
    # Problem Resolvers
    # ============================================================================

    async def resolve_daily_problem(self) -> Optional[DailyProblem]:
        """Get today's daily problem."""
        try:
            daily_problem = await self.problem_service.get_daily_problem()
            return self.converter.daily_problem_to_graphql(daily_problem)
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching daily problem: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching daily problem: {str(e)}")
            return None

    async def resolve_problem(self, title_slug: str) -> Optional[Problem]:
        """Get problem by title slug."""
        try:
            problem = await self.problem_service.get_problem_by_slug(title_slug)
            return self.converter.problem_to_graphql(problem)
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching problem {title_slug}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching problem {title_slug}: {str(e)}")
            return None

    async def resolve_problems(
        self, 
        category_slug: Optional[str] = None,
        pagination: Optional[PaginationInput] = None,
        filters: Optional[ProblemFilters] = None
    ) -> ProblemList:
        """Get list of problems with optional filtering."""
        try:
            limit = pagination.limit if pagination else 50
            skip = pagination.skip if pagination else 0
            
            # Build filters dictionary
            filter_dict = {}
            if filters:
                if filters.difficulty:
                    filter_dict["difficulty"] = filters.difficulty.upper()
                if filters.tags:
                    filter_dict["tags"] = filters.tags
                if filters.search_keywords:
                    filter_dict["searchKeywords"] = filters.search_keywords
                if filters.is_paid_only is not None:
                    filter_dict["isPaidOnly"] = filters.is_paid_only
            
            problems_data = await self.problem_service.get_problems_list(
                category_slug=category_slug or "",
                limit=limit,
                skip=skip,
                filters=filter_dict if filter_dict else None
            )
            
            return self.converter.problem_list_dict_to_graphql(problems_data)
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching problems list: {str(e)}")
            return ProblemList(total=0, questions=[])
        except Exception as e:
            logger.error(f"Unexpected error fetching problems list: {str(e)}")
            return ProblemList(total=0, questions=[])

    async def resolve_problems_by_difficulty(
        self,
        difficulty: DifficultyLevel,
        pagination: Optional[PaginationInput] = None
    ) -> ProblemList:
        """Get problems filtered by difficulty level."""
        try:
            limit = pagination.limit if pagination else 50
            skip = pagination.skip if pagination else 0
            
            problems_data = await self.problem_service.get_problems_by_difficulty(
                difficulty=difficulty.value,
                limit=limit,
                skip=skip
            )
            
            return self.converter.problem_list_dict_to_graphql(problems_data)
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching problems by difficulty {difficulty}: {str(e)}")
            return ProblemList(total=0, questions=[])
        except Exception as e:
            logger.error(f"Unexpected error fetching problems by difficulty {difficulty}: {str(e)}")
            return ProblemList(total=0, questions=[])

    async def resolve_problems_by_tags(
        self,
        tags: List[str],
        pagination: Optional[PaginationInput] = None
    ) -> ProblemList:
        """Get problems filtered by topic tags."""
        try:
            limit = pagination.limit if pagination else 50
            skip = pagination.skip if pagination else 0
            
            problems_data = await self.problem_service.get_problems_by_tags(
                tags=tags,
                limit=limit,
                skip=skip
            )
            
            return self.converter.problem_list_dict_to_graphql(problems_data)
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching problems by tags {tags}: {str(e)}")
            return ProblemList(total=0, questions=[])
        except Exception as e:
            logger.error(f"Unexpected error fetching problems by tags {tags}: {str(e)}")
            return ProblemList(total=0, questions=[])

    async def resolve_search_problems(
        self,
        query: str,
        pagination: Optional[PaginationInput] = None
    ) -> ProblemList:
        """Search problems by title or content."""
        try:
            limit = pagination.limit if pagination else 50
            skip = pagination.skip if pagination else 0
            
            problems_data = await self.problem_service.search_problems(
                query=query,
                limit=limit,
                skip=skip
            )
            
            return self.converter.problem_list_dict_to_graphql(problems_data)
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error searching problems with query '{query}': {str(e)}")
            return ProblemList(total=0, questions=[])
        except Exception as e:
            logger.error(f"Unexpected error searching problems with query '{query}': {str(e)}")
            return ProblemList(total=0, questions=[])

    async def resolve_random_problem(
        self,
        difficulty: Optional[DifficultyLevel] = None,
        tags: Optional[List[str]] = None
    ) -> Optional[Problem]:
        """Get a random problem, optionally filtered by difficulty and/or tags."""
        try:
            difficulty_str = difficulty.value if difficulty else None
            problem = await self.problem_service.get_random_problem(
                difficulty=difficulty_str,
                tags=tags
            )
            return self.converter.problem_to_graphql(problem)
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching random problem: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching random problem: {str(e)}")
            return None

    async def resolve_official_solution(self, title_slug: str) -> Optional[OfficialSolution]:
        """Get the official solution for a specific problem."""
        try:
            solution_data = await self.problem_service.get_official_solution(title_slug)
            return self.converter.official_solution_dict_to_graphql(solution_data)
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching official solution for {title_slug}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching official solution for {title_slug}: {str(e)}")
            return None

    # ============================================================================
    # Contest Resolvers
    # ============================================================================

    async def resolve_contests(
        self,
        filters: Optional[ContestFilters] = None
    ) -> List[Contest]:
        """Get list of all contests."""
        try:
            contests = await self.contest_service.get_all_contests()
            
            # Apply filters if provided
            if filters:
                filtered_contests = []
                for contest in contests:
                    # Filter by year
                    if filters.year and contest.start_time.year != filters.year:
                        continue
                    # Filter by virtual status
                    if filters.is_virtual is not None and contest.is_virtual != filters.is_virtual:
                        continue
                    # Filter by private status
                    if filters.is_private is not None and contest.is_private != filters.is_private:
                        continue
                    filtered_contests.append(contest)
                contests = filtered_contests
            
            return [self.converter.contest_to_graphql(contest) for contest in contests]
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching contests: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching contests: {str(e)}")
            return []

    async def resolve_upcoming_contests(
        self,
        limit: Optional[int] = None
    ) -> List[Contest]:
        """Get upcoming contests that haven't started yet."""
        try:
            contests_data = await self.contest_service.get_upcoming_contests(limit)
            
            contests = []
            for contest_dict in contests_data:
                contest = Contest(
                    contest_id=contest_dict.get("contestId", 0),
                    title=contest_dict.get("title", ""),
                    title_slug=contest_dict.get("titleSlug", ""),
                    start_time=contest_dict.get("startTime"),
                    duration=contest_dict.get("duration", 0),
                    is_virtual=contest_dict.get("isVirtual", False),
                    is_private=contest_dict.get("isPrivate", False),
                    description=contest_dict.get("description"),
                    card_img=contest_dict.get("cardImg"),
                    origin_start_time=contest_dict.get("originStartTime")
                )
                contests.append(contest)
            
            return contests
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching upcoming contests: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching upcoming contests: {str(e)}")
            return []

    async def resolve_past_contests(
        self,
        limit: Optional[int] = None,
        days_back: Optional[int] = 30
    ) -> List[Contest]:
        """Get past contests that have already finished."""
        try:
            contests_data = await self.contest_service.get_past_contests(
                limit=limit,
                days_back=days_back or 30
            )
            
            contests = []
            for contest_dict in contests_data:
                contest = Contest(
                    contest_id=contest_dict.get("contestId", 0),
                    title=contest_dict.get("title", ""),
                    title_slug=contest_dict.get("titleSlug", ""),
                    start_time=contest_dict.get("startTime"),
                    duration=contest_dict.get("duration", 0),
                    is_virtual=contest_dict.get("isVirtual", False),
                    is_private=contest_dict.get("isPrivate", False),
                    description=contest_dict.get("description"),
                    card_img=contest_dict.get("cardImg"),
                    origin_start_time=contest_dict.get("originStartTime")
                )
                contests.append(contest)
            
            return contests
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching past contests: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching past contests: {str(e)}")
            return []

    async def resolve_contest_by_slug(self, title_slug: str) -> Optional[Contest]:
        """Get a specific contest by its title slug."""
        try:
            contest_data = await self.contest_service.get_contest_by_slug(title_slug)
            
            if not contest_data:
                return None
            
            return Contest(
                contest_id=contest_data.get("contestId", 0),
                title=contest_data.get("title", ""),
                title_slug=contest_data.get("titleSlug", ""),
                start_time=contest_data.get("startTime"),
                duration=contest_data.get("duration", 0),
                is_virtual=contest_data.get("isVirtual", False),
                is_private=contest_data.get("isPrivate", False),
                description=contest_data.get("description"),
                card_img=contest_data.get("cardImg"),
                origin_start_time=contest_data.get("originStartTime")
            )
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error fetching contest {title_slug}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching contest {title_slug}: {str(e)}")
            return None

    async def resolve_search_contests(
        self,
        query: str,
        limit: Optional[int] = None
    ) -> List[Contest]:
        """Search contests by title."""
        try:
            contests_data = await self.contest_service.search_contests(query, limit)
            
            contests = []
            for contest_dict in contests_data:
                contest = Contest(
                    contest_id=contest_dict.get("contestId", 0),
                    title=contest_dict.get("title", ""),
                    title_slug=contest_dict.get("titleSlug", ""),
                    start_time=contest_dict.get("startTime"),
                    duration=contest_dict.get("duration", 0),
                    is_virtual=contest_dict.get("isVirtual", False),
                    is_private=contest_dict.get("isPrivate", False),
                    description=contest_dict.get("description"),
                    card_img=contest_dict.get("cardImg"),
                    origin_start_time=contest_dict.get("originStartTime")
                )
                contests.append(contest)
            
            return contests
        except (LeetCodeAPIError, ValueError) as e:
            logger.error(f"Error searching contests with query '{query}': {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error searching contests with query '{query}': {str(e)}")
            return []