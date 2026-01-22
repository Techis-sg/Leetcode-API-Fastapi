"""Contest-related Pydantic models for the LeetCode API."""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class Contest(BaseModel):
    """
    Model for LeetCode contests.
    
    Represents contest information including timing, type, and metadata.
    """
    contest_id: int = Field(
        description="Unique contest identifier",
        example=123,
        ge=1
    )
    title: str = Field(
        description="Contest title/name",
        example="Weekly Contest 123"
    )
    title_slug: str = Field(
        description="URL-friendly contest slug",
        example="weekly-contest-123"
    )
    start_time: datetime = Field(
        description="Contest start time in ISO 8601 format",
        example="2024-01-22T10:30:00Z"
    )
    duration: int = Field(
        description="Contest duration in seconds",
        example=5400,
        ge=0
    )
    is_virtual: bool = Field(
        description="Whether this is a virtual contest",
        example=False
    )
    is_private: bool = Field(
        description="Whether this is a private contest",
        example=False
    )
    description: Optional[str] = Field(
        None,
        description="Contest description or additional information",
        example="Weekly programming contest with 4 problems"
    )
    card_img: Optional[str] = Field(
        None,
        description="URL to contest card image",
        example="https://assets.leetcode.com/contest/weekly-123.png"
    )
    origin_start_time: Optional[datetime] = Field(
        None,
        description="Original start time (for rescheduled contests)",
        example="2024-01-22T10:30:00Z"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "contest_id": 123,
                "title": "Weekly Contest 123",
                "title_slug": "weekly-contest-123",
                "start_time": "2024-01-22T10:30:00Z",
                "duration": 5400,
                "is_virtual": False,
                "is_private": False,
                "description": "Weekly programming contest with 4 problems"
            }
        }


class ContestRanking(BaseModel):
    """
    Model for contest ranking information.
    
    Represents a user's performance and ranking in a specific contest.
    """
    user_slug: str = Field(
        description="User's slug identifier",
        example="johndoe123"
    )
    username: str = Field(
        description="User's display name",
        example="johndoe123"
    )
    real_name: Optional[str] = Field(
        None,
        description="User's real name (if public)",
        example="John Doe"
    )
    user_avatar: str = Field(
        description="URL to user's avatar image",
        example="https://assets.leetcode.com/users/avatars/avatar_1234567890.png"
    )
    country_code: Optional[str] = Field(
        None,
        description="User's country code (ISO 3166-1 alpha-2)",
        example="US"
    )
    country_name: Optional[str] = Field(
        None,
        description="User's country name",
        example="United States"
    )
    rank: int = Field(
        description="User's rank in the contest",
        example=42,
        ge=1
    )
    score: int = Field(
        description="User's total score in the contest",
        example=18,
        ge=0
    )
    finish_time: int = Field(
        description="Time when user finished (seconds from contest start)",
        example=3600,
        ge=0
    )
    problem_solved_count: int = Field(
        description="Number of problems solved",
        example=3,
        ge=0
    )
    total_time: int = Field(
        description="Total time spent on solved problems (seconds)",
        example=3600,
        ge=0
    )
    data_region: Optional[str] = Field(
        None,
        description="Data region for the user",
        example="US"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "user_slug": "johndoe123",
                "username": "johndoe123",
                "real_name": "John Doe",
                "user_avatar": "https://assets.leetcode.com/users/avatars/avatar_1234567890.png",
                "country_code": "US",
                "country_name": "United States",
                "rank": 42,
                "score": 18,
                "finish_time": 3600,
                "problem_solved_count": 3,
                "total_time": 3600
            }
        }


class ContestHistory(BaseModel):
    """
    Model for user's contest history.
    
    Represents a user's participation and performance in a specific contest.
    """
    contest: Contest = Field(
        description="Contest information"
    )
    ranking: Optional[ContestRanking] = Field(
        None,
        description="User's ranking in this contest (if participated)"
    )
    problems_solved: int = Field(
        description="Number of problems solved by the user",
        example=3,
        ge=0
    )
    total_problems: int = Field(
        description="Total number of problems in the contest",
        example=4,
        ge=0
    )
    rating: Optional[int] = Field(
        None,
        description="User's rating after this contest",
        example=1850
    )
    rating_change: Optional[int] = Field(
        None,
        description="Change in rating from this contest",
        example=25
    )
    attended: bool = Field(
        True,
        description="Whether the user attended this contest",
        example=True
    )

    class Config:
        json_schema_extra = {
            "example": {
                "contest": {
                    "contest_id": 123,
                    "title": "Weekly Contest 123",
                    "title_slug": "weekly-contest-123",
                    "start_time": "2024-01-22T10:30:00Z",
                    "duration": 5400
                },
                "problems_solved": 3,
                "total_problems": 4,
                "rating": 1850,
                "rating_change": 25,
                "attended": True
            }
        }