"""User-related Pydantic models for the LeetCode API."""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class Badge(BaseModel):
    """
    Model for user badges.
    
    Represents achievements and badges earned by users on LeetCode.
    """
    name: str = Field(
        description="Internal badge name/identifier",
        example="annual-badge-2023"
    )
    icon: str = Field(
        description="URL or path to the badge icon image",
        example="https://assets.leetcode.com/badges/annual-2023.png"
    )
    display_name: Optional[str] = Field(
        None,
        description="Human-readable badge display name",
        example="Annual Badge 2023"
    )
    creation_date: Optional[datetime] = Field(
        None,
        description="Date when the badge was earned",
        example="2023-12-31T23:59:59Z"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "name": "annual-badge-2023",
                "icon": "https://assets.leetcode.com/badges/annual-2023.png",
                "display_name": "Annual Badge 2023",
                "creation_date": "2023-12-31T23:59:59Z"
            }
        }


class UserProfile(BaseModel):
    """
    Model for user profile information.
    
    Contains comprehensive user profile data including personal information,
    rankings, and social links.
    """
    real_name: Optional[str] = Field(
        None,
        description="User's real name (if public)",
        example="John Doe"
    )
    user_avatar: str = Field(
        description="URL to user's avatar image",
        example="https://assets.leetcode.com/users/avatars/avatar_1234567890.png"
    )
    birthday: Optional[str] = Field(
        None,
        description="User's birthday in YYYY-MM-DD format",
        example="1990-01-15"
    )
    ranking: int = Field(
        description="User's global ranking on LeetCode",
        example=12345,
        ge=1
    )
    reputation: int = Field(
        description="User's reputation score",
        example=1500,
        ge=0
    )
    websites: List[str] = Field(
        default_factory=list,
        description="List of user's website URLs",
        example=["https://johndoe.dev", "https://github.com/johndoe"]
    )
    country_name: Optional[str] = Field(
        None,
        description="User's country name",
        example="United States"
    )
    company: Optional[str] = Field(
        None,
        description="User's company/employer",
        example="Tech Corp"
    )
    school: Optional[str] = Field(
        None,
        description="User's school/university",
        example="MIT"
    )
    skill_tags: List[str] = Field(
        default_factory=list,
        description="List of user's skill tags",
        example=["Dynamic Programming", "Graph Theory", "System Design"]
    )
    about_me: Optional[str] = Field(
        None,
        description="User's bio/about me section",
        example="Software engineer passionate about algorithms and problem solving."
    )

    class Config:
        json_schema_extra = {
            "example": {
                "real_name": "John Doe",
                "user_avatar": "https://assets.leetcode.com/users/avatars/avatar_1234567890.png",
                "birthday": "1990-01-15",
                "ranking": 12345,
                "reputation": 1500,
                "websites": ["https://johndoe.dev"],
                "country_name": "United States",
                "company": "Tech Corp",
                "school": "MIT",
                "skill_tags": ["Dynamic Programming", "Graph Theory"],
                "about_me": "Software engineer passionate about algorithms."
            }
        }


class SubmissionStats(BaseModel):
    """
    Model for submission statistics by difficulty.
    
    Represents user's problem-solving statistics broken down by difficulty level.
    """
    difficulty: str = Field(
        description="Problem difficulty level",
        example="Medium"
    )
    count: int = Field(
        description="Number of problems solved at this difficulty",
        example=150,
        ge=0
    )
    submissions: int = Field(
        description="Total number of submissions at this difficulty",
        example=300,
        ge=0
    )

    class Config:
        json_schema_extra = {
            "example": {
                "difficulty": "Medium",
                "count": 150,
                "submissions": 300
            }
        }


class UserData(BaseModel):
    """
    Complete user data model.
    
    Comprehensive model containing all user information including profile,
    badges, statistics, and social links.
    """
    username: str = Field(
        description="LeetCode username",
        example="johndoe123"
    )
    github_url: Optional[str] = Field(
        None,
        description="User's GitHub profile URL",
        example="https://github.com/johndoe"
    )
    twitter_url: Optional[str] = Field(
        None,
        description="User's Twitter profile URL", 
        example="https://twitter.com/johndoe"
    )
    linkedin_url: Optional[str] = Field(
        None,
        description="User's LinkedIn profile URL",
        example="https://linkedin.com/in/johndoe"
    )
    profile: UserProfile = Field(
        description="User's profile information"
    )
    badges: List[Badge] = Field(
        default_factory=list,
        description="List of badges earned by the user"
    )
    active_badge: Optional[Badge] = Field(
        None,
        description="Currently active/displayed badge"
    )
    upcoming_badges: List[Badge] = Field(
        default_factory=list,
        description="List of badges the user is close to earning"
    )
    submit_stats: Dict[str, List[SubmissionStats]] = Field(
        default_factory=dict,
        description="Submission statistics organized by category",
        example={
            "acSubmissionNum": [
                {"difficulty": "Easy", "count": 100, "submissions": 120},
                {"difficulty": "Medium", "count": 150, "submissions": 300},
                {"difficulty": "Hard", "count": 50, "submissions": 200}
            ]
        }
    )
    submission_calendar: Optional[str] = Field(
        None,
        description="JSON string containing submission calendar data",
        example='{"1640995200": 3, "1641081600": 1}'
    )

    class Config:
        json_schema_extra = {
            "example": {
                "username": "johndoe123",
                "github_url": "https://github.com/johndoe",
                "twitter_url": "https://twitter.com/johndoe",
                "linkedin_url": "https://linkedin.com/in/johndoe",
                "profile": {
                    "real_name": "John Doe",
                    "user_avatar": "https://assets.leetcode.com/users/avatars/avatar_1234567890.png",
                    "ranking": 12345,
                    "reputation": 1500,
                    "country_name": "United States",
                    "company": "Tech Corp"
                },
                "badges": [
                    {
                        "name": "annual-badge-2023",
                        "icon": "https://assets.leetcode.com/badges/annual-2023.png",
                        "display_name": "Annual Badge 2023"
                    }
                ],
                "submit_stats": {
                    "acSubmissionNum": [
                        {"difficulty": "Easy", "count": 100, "submissions": 120},
                        {"difficulty": "Medium", "count": 150, "submissions": 300}
                    ]
                }
            }
        }