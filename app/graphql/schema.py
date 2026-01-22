"""
Strawberry GraphQL schema definition for LeetCode API.
"""

import strawberry
from typing import List, Optional, Dict, Any
from datetime import datetime


# ============================================================================
# GraphQL Types (Output Types)
# ============================================================================

@strawberry.type
class Badge:
    """GraphQL type for user badges."""
    name: str
    icon: str
    display_name: Optional[str] = None
    creation_date: Optional[datetime] = None


@strawberry.type
class UserProfile:
    """GraphQL type for user profile information."""
    real_name: Optional[str] = None
    user_avatar: str
    birthday: Optional[str] = None
    ranking: int
    reputation: int
    websites: List[str]
    country_name: Optional[str] = None
    company: Optional[str] = None
    school: Optional[str] = None
    skill_tags: List[str]
    about_me: Optional[str] = None


@strawberry.type
class SubmissionStats:
    """GraphQL type for submission statistics."""
    difficulty: str
    count: int
    submissions: int


@strawberry.type
class User:
    """GraphQL type for user data."""
    username: str
    github_url: Optional[str] = None
    twitter_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    profile: UserProfile
    badges: List[Badge]
    active_badge: Optional[Badge] = None
    upcoming_badges: List[Badge]
    submission_calendar: Optional[str] = None


@strawberry.type
class TopicTag:
    """GraphQL type for problem topic tags."""
    name: str
    slug: str
    translated_name: Optional[str] = None


@strawberry.type
class CodeSnippet:
    """GraphQL type for code snippets."""
    lang: str
    lang_slug: str
    code: str


@strawberry.type
class Problem:
    """GraphQL type for problem data."""
    question_id: int
    question_frontend_id: int
    title: str
    title_slug: str
    content: str
    difficulty: str
    likes: int
    dislikes: int
    is_paid_only: bool
    topic_tags: List[TopicTag]
    code_snippets: List[CodeSnippet]
    hints: List[str]
    example_testcases: Optional[str] = None


@strawberry.type
class DailyProblem:
    """GraphQL type for daily problem."""
    date: str
    link: str
    question: Problem


@strawberry.type
class Contest:
    """GraphQL type for contest data."""
    contest_id: int
    title: str
    title_slug: str
    start_time: datetime
    duration: int
    is_virtual: bool
    is_private: bool
    description: Optional[str] = None
    card_img: Optional[str] = None
    origin_start_time: Optional[datetime] = None


@strawberry.type
class ContestRanking:
    """GraphQL type for contest ranking information."""
    user_slug: str
    username: str
    real_name: Optional[str] = None
    user_avatar: str
    country_code: Optional[str] = None
    country_name: Optional[str] = None
    rank: int
    score: int
    finish_time: int
    problem_solved_count: int
    total_time: int
    data_region: Optional[str] = None


@strawberry.type
class ContestHistory:
    """GraphQL type for user's contest history."""
    contest: Contest
    ranking: Optional[ContestRanking] = None
    problems_solved: int
    total_problems: int
    rating: Optional[int] = None
    rating_change: Optional[int] = None
    attended: bool = True


@strawberry.type
class Submission:
    """GraphQL type for submission data."""
    title: str
    title_slug: str
    timestamp: str
    status_display: str
    lang: str
    runtime: Optional[str] = None
    memory: Optional[str] = None
    url: Optional[str] = None


@strawberry.type
class LanguageStats:
    """GraphQL type for language statistics."""
    language_name: str
    problem_count: int


@strawberry.type
class SkillStats:
    """GraphQL type for skill/topic statistics."""
    tag_name: str
    tag_slug: str
    problem_solved: int
    problem_count: int


@strawberry.type
class OfficialSolution:
    """GraphQL type for official problem solutions."""
    id: str
    title: str
    content: str
    content_type_id: int
    can_see_detail: bool
    rating_count: int
    rating: float


@strawberry.type
class ProblemList:
    """GraphQL type for paginated problem lists."""
    total: int
    questions: List[Problem]


@strawberry.type
class CalendarData:
    """GraphQL type for user submission calendar."""
    active_years: List[int]
    streak: int
    total_active_days: int
    dcc_badges: List[Badge]
    submission_calendar: str


# ============================================================================
# Input Types (for query parameters)
# ============================================================================

@strawberry.input
class ProblemFilters:
    """Input type for problem filtering."""
    difficulty: Optional[str] = None
    tags: Optional[List[str]] = None
    search_keywords: Optional[str] = None
    is_paid_only: Optional[bool] = None


@strawberry.input
class PaginationInput:
    """Input type for pagination parameters."""
    limit: Optional[int] = 50
    skip: Optional[int] = 0


@strawberry.input
class ContestFilters:
    """Input type for contest filtering."""
    year: Optional[int] = None
    is_virtual: Optional[bool] = None
    is_private: Optional[bool] = None


@strawberry.input
class UserSubmissionFilters:
    """Input type for user submission filtering."""
    limit: Optional[int] = 20
    status: Optional[str] = None  # "Accepted", "Wrong Answer", etc.
    lang: Optional[str] = None


# ============================================================================
# Enums
# ============================================================================

from enum import Enum

class DifficultyLevelEnum(Enum):
    """Enum for problem difficulty levels."""
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"

class SubmissionStatusEnum(Enum):
    """Enum for submission status."""
    ACCEPTED = "Accepted"
    WRONG_ANSWER = "Wrong Answer"
    TIME_LIMIT_EXCEEDED = "Time Limit Exceeded"
    MEMORY_LIMIT_EXCEEDED = "Memory Limit Exceeded"
    RUNTIME_ERROR = "Runtime Error"
    COMPILE_ERROR = "Compile Error"

class ProgrammingLanguageEnum(Enum):
    """Enum for programming languages."""
    PYTHON = "python"
    PYTHON3 = "python3"
    JAVA = "java"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    CPP = "cpp"
    C = "c"
    CSHARP = "csharp"
    GO = "golang"
    RUST = "rust"
    KOTLIN = "kotlin"
    SWIFT = "swift"
    RUBY = "ruby"
    PHP = "php"
    SCALA = "scala"

# Create GraphQL enums from the Python enums
DifficultyLevel = strawberry.enum(DifficultyLevelEnum)
SubmissionStatus = strawberry.enum(SubmissionStatusEnum)
ProgrammingLanguage = strawberry.enum(ProgrammingLanguageEnum)

# ============================================================================
# Query Root
# ============================================================================

@strawberry.type
class Query:
    """GraphQL query root."""
    
    @strawberry.field
    async def user(self, username: str) -> Optional[User]:
        """Get user profile by username."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_user(username)
    
    @strawberry.field
    async def user_badges(self, username: str) -> List[Badge]:
        """Get user badges by username."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_user_badges(username)
    
    @strawberry.field
    async def user_submissions(
        self, 
        username: str, 
        filters: Optional[UserSubmissionFilters] = None
    ) -> List[Submission]:
        """Get user's recent submissions."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_user_submissions(username, filters)
    
    @strawberry.field
    async def user_ac_submissions(
        self, 
        username: str, 
        filters: Optional[UserSubmissionFilters] = None
    ) -> List[Submission]:
        """Get user's recent accepted submissions."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_user_ac_submissions(username, filters)
    
    @strawberry.field
    async def user_language_stats(self, username: str) -> List[LanguageStats]:
        """Get user's programming language statistics."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_user_language_stats(username)
    
    @strawberry.field
    async def user_skill_stats(self, username: str) -> List[SkillStats]:
        """Get user's skill/topic statistics."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_user_skill_stats(username)
    
    @strawberry.field
    async def user_contest_ranking(self, username: str) -> Optional[ContestRanking]:
        """Get user's contest ranking information."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_user_contest_ranking(username)
    
    @strawberry.field
    async def user_contest_history(self, username: str) -> List[ContestHistory]:
        """Get user's contest participation history."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_user_contest_history(username)
    
    @strawberry.field
    async def user_calendar(self, username: str, year: int) -> Optional[CalendarData]:
        """Get user's submission calendar for a specific year."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_user_calendar(username, year)
    
    @strawberry.field
    async def daily_problem(self) -> Optional[DailyProblem]:
        """Get today's daily problem."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_daily_problem()
    
    @strawberry.field
    async def problem(self, title_slug: str) -> Optional[Problem]:
        """Get problem by title slug."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_problem(title_slug)
    
    @strawberry.field
    async def problems(
        self, 
        category_slug: Optional[str] = None,
        pagination: Optional[PaginationInput] = None,
        filters: Optional[ProblemFilters] = None
    ) -> ProblemList:
        """Get list of problems with optional filtering."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_problems(category_slug, pagination, filters)
    
    @strawberry.field
    async def problems_by_difficulty(
        self,
        difficulty: DifficultyLevel,
        pagination: Optional[PaginationInput] = None
    ) -> ProblemList:
        """Get problems filtered by difficulty level."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_problems_by_difficulty(difficulty, pagination)
    
    @strawberry.field
    async def problems_by_tags(
        self,
        tags: List[str],
        pagination: Optional[PaginationInput] = None
    ) -> ProblemList:
        """Get problems filtered by topic tags."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_problems_by_tags(tags, pagination)
    
    @strawberry.field
    async def search_problems(
        self,
        query: str,
        pagination: Optional[PaginationInput] = None
    ) -> ProblemList:
        """Search problems by title or content."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_search_problems(query, pagination)
    
    @strawberry.field
    async def random_problem(
        self,
        difficulty: Optional[DifficultyLevel] = None,
        tags: Optional[List[str]] = None
    ) -> Optional[Problem]:
        """Get a random problem, optionally filtered by difficulty and/or tags."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_random_problem(difficulty, tags)
    
    @strawberry.field
    async def official_solution(self, title_slug: str) -> Optional[OfficialSolution]:
        """Get the official solution for a specific problem."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_official_solution(title_slug)
    
    @strawberry.field
    async def contests(
        self,
        filters: Optional[ContestFilters] = None
    ) -> List[Contest]:
        """Get list of all contests."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_contests(filters)
    
    @strawberry.field
    async def upcoming_contests(
        self,
        limit: Optional[int] = None
    ) -> List[Contest]:
        """Get upcoming contests that haven't started yet."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_upcoming_contests(limit)
    
    @strawberry.field
    async def past_contests(
        self,
        limit: Optional[int] = None,
        days_back: Optional[int] = 30
    ) -> List[Contest]:
        """Get past contests that have already finished."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_past_contests(limit, days_back)
    
    @strawberry.field
    async def contest_by_slug(self, title_slug: str) -> Optional[Contest]:
        """Get a specific contest by its title slug."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_contest_by_slug(title_slug)
    
    @strawberry.field
    async def search_contests(
        self,
        query: str,
        limit: Optional[int] = None
    ) -> List[Contest]:
        """Search contests by title."""
        from app.graphql.resolvers import GraphQLResolvers
        resolvers = GraphQLResolvers()
        return await resolvers.resolve_search_contests(query, limit)


# ============================================================================
# Schema Definition
# ============================================================================

# Create the GraphQL schema
schema = strawberry.Schema(query=Query)