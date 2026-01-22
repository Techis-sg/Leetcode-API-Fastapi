"""Problem-related Pydantic models for the LeetCode API."""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class TopicTag(BaseModel):
    """
    Model for problem topic tags.
    
    Represents categorization tags for problems (e.g., Dynamic Programming, Arrays).
    """
    name: str = Field(
        description="Human-readable tag name",
        example="Dynamic Programming"
    )
    slug: str = Field(
        description="URL-friendly tag slug",
        example="dynamic-programming"
    )
    translated_name: Optional[str] = Field(
        None,
        description="Translated tag name for localization",
        example="动态规划"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Dynamic Programming",
                "slug": "dynamic-programming",
                "translated_name": "动态规划"
            }
        }


class CodeSnippet(BaseModel):
    """
    Model for code snippets in different languages.
    
    Represents starter code templates provided for each programming language.
    """
    lang: str = Field(
        description="Programming language display name",
        example="Python3"
    )
    lang_slug: str = Field(
        description="Programming language slug identifier",
        example="python3"
    )
    code: str = Field(
        description="Starter code template for the language",
        example="class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:\n        pass"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "lang": "Python3",
                "lang_slug": "python3",
                "code": "class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:\n        pass"
            }
        }


class Problem(BaseModel):
    """
    Model for LeetCode problems.
    
    Comprehensive model containing all problem information including content,
    difficulty, statistics, and related data.
    """
    question_id: int = Field(
        description="Internal question ID",
        example=1,
        ge=1
    )
    question_frontend_id: int = Field(
        description="Frontend question ID (displayed to users)",
        example=1,
        ge=1
    )
    title: str = Field(
        description="Problem title",
        example="Two Sum"
    )
    title_slug: str = Field(
        description="URL-friendly problem slug",
        example="two-sum"
    )
    content: str = Field(
        description="Problem description in HTML format",
        example="<p>Given an array of integers <code>nums</code> and an integer <code>target</code>...</p>"
    )
    difficulty: str = Field(
        description="Problem difficulty level",
        example="Easy"
    )
    likes: int = Field(
        description="Number of likes/upvotes",
        example=15234,
        ge=0
    )
    dislikes: int = Field(
        description="Number of dislikes/downvotes", 
        example=892,
        ge=0
    )
    is_paid_only: bool = Field(
        description="Whether the problem requires LeetCode Premium",
        example=False
    )
    topic_tags: List[TopicTag] = Field(
        default_factory=list,
        description="List of topic tags associated with the problem"
    )
    code_snippets: List[CodeSnippet] = Field(
        default_factory=list,
        description="Code templates for different programming languages"
    )
    hints: List[str] = Field(
        default_factory=list,
        description="List of hints to help solve the problem",
        example=["Use a hash map to store the complement of each number"]
    )
    similar_questions: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="List of similar problems",
        example=[{"title": "3Sum", "titleSlug": "3sum", "difficulty": "Medium"}]
    )
    example_testcases: Optional[str] = Field(
        None,
        description="Example test cases for the problem",
        example="[2,7,11,15]\n9\n[3,2,4]\n6"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "question_id": 1,
                "question_frontend_id": 1,
                "title": "Two Sum",
                "title_slug": "two-sum",
                "content": "<p>Given an array of integers <code>nums</code> and an integer <code>target</code>, return <em>indices of the two numbers such that they add up to <code>target</code></em>.</p>",
                "difficulty": "Easy",
                "likes": 15234,
                "dislikes": 892,
                "is_paid_only": False,
                "topic_tags": [
                    {
                        "name": "Array",
                        "slug": "array"
                    },
                    {
                        "name": "Hash Table", 
                        "slug": "hash-table"
                    }
                ],
                "hints": ["Use a hash map to store the complement of each number"],
                "similar_questions": [
                    {
                        "title": "3Sum",
                        "titleSlug": "3sum", 
                        "difficulty": "Medium"
                    }
                ]
            }
        }


class DailyProblem(BaseModel):
    """
    Model for daily coding challenge problems.
    
    Represents the daily problem challenge with associated metadata.
    """
    date: str = Field(
        description="Date of the daily problem in YYYY-MM-DD format",
        example="2024-01-22"
    )
    link: str = Field(
        description="URL link to the problem on LeetCode",
        example="https://leetcode.com/problems/two-sum/"
    )
    question: Problem = Field(
        description="Complete problem information"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "date": "2024-01-22",
                "link": "https://leetcode.com/problems/two-sum/",
                "question": {
                    "question_id": 1,
                    "question_frontend_id": 1,
                    "title": "Two Sum",
                    "title_slug": "two-sum",
                    "difficulty": "Easy",
                    "likes": 15234,
                    "dislikes": 892,
                    "is_paid_only": False
                }
            }
        }