"""
GraphQL queries module for LeetCode API.

This module contains all GraphQL queries organized by domain:
- User queries: user profiles, submissions, contests, calendar, etc.
- Problem queries: daily problems, problem lists, individual problems, solutions
- Contest queries: contest lists and contest details
- Discussion queries: discussion topics, comments, trending discussions
"""

# User queries
from .user_queries import (
    USER_PROFILE_QUERY,
    GET_USER_PROFILE_QUERY,
    RECENT_AC_SUBMISSIONS_QUERY,
    RECENT_SUBMISSIONS_QUERY,
    LANGUAGE_STATS_QUERY,
    SKILL_STATS_QUERY,
    USER_CONTEST_RANKING_QUERY,
    USER_PROFILE_CALENDAR_QUERY,
    USER_QUESTION_PROGRESS_QUERY,
)

# Problem queries
from .problem_queries import (
    DAILY_PROBLEM_QUERY,
    PROBLEM_LIST_QUERY,
    SELECT_PROBLEM_QUERY,
    OFFICIAL_SOLUTION_QUERY,
)

# Contest queries
from .contest_queries import (
    ALL_CONTESTS_QUERY,
    USER_CONTEST_RANKING_QUERY as CONTEST_USER_RANKING_QUERY,
)

# Discussion queries
from .discussion_queries import (
    DISCUSS_TOPIC_QUERY,
    DISCUSS_COMMENTS_QUERY,
    TRENDING_DISCUSS_QUERY,
)

__all__ = [
    # User queries
    "USER_PROFILE_QUERY",
    "GET_USER_PROFILE_QUERY",
    "RECENT_AC_SUBMISSIONS_QUERY",
    "RECENT_SUBMISSIONS_QUERY",
    "LANGUAGE_STATS_QUERY",
    "SKILL_STATS_QUERY",
    "USER_CONTEST_RANKING_QUERY",
    "USER_PROFILE_CALENDAR_QUERY",
    "USER_QUESTION_PROGRESS_QUERY",
    # Problem queries
    "DAILY_PROBLEM_QUERY",
    "PROBLEM_LIST_QUERY",
    "SELECT_PROBLEM_QUERY",
    "OFFICIAL_SOLUTION_QUERY",
    # Contest queries
    "ALL_CONTESTS_QUERY",
    "CONTEST_USER_RANKING_QUERY",
    # Discussion queries
    "DISCUSS_TOPIC_QUERY",
    "DISCUSS_COMMENTS_QUERY",
    "TRENDING_DISCUSS_QUERY",
]
