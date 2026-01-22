"""
Mock fixtures for LeetCode API responses.
These fixtures provide realistic test data for all API endpoints.
"""

from typing import Dict, Any, List
import json
from datetime import datetime, timedelta


class LeetCodeMockResponses:
    """Centralized mock responses for LeetCode GraphQL API."""
    
    @staticmethod
    def user_profile_response(username: str = "testuser") -> Dict[str, Any]:
        """Mock response for user profile query."""
        return {
            "data": {
                "matchedUser": {
                    "username": username,
                    "githubUrl": f"https://github.com/{username}",
                    "twitterUrl": f"https://twitter.com/{username}",
                    "linkedinUrl": f"https://linkedin.com/in/{username}",
                    "profile": {
                        "realName": "Test User",
                        "userAvatar": f"https://assets.leetcode.com/users/{username}/avatar.png",
                        "birthday": "1990-01-01",
                        "ranking": 12345,
                        "reputation": 1500,
                        "websites": ["https://example.com"],
                        "countryName": "United States",
                        "company": "Tech Corp",
                        "school": "University of Technology",
                        "skillTags": ["Python", "JavaScript", "Algorithms"],
                        "aboutMe": "Software engineer passionate about algorithms"
                    },
                    "badges": [
                        {
                            "name": "annual-badge-2023",
                            "icon": "https://assets.leetcode.com/static_assets/marketing/2023.png",
                            "displayName": "Annual Badge 2023",
                            "creationDate": "2023-01-01T00:00:00Z"
                        }
                    ],
                    "activeBadge": {
                        "name": "annual-badge-2023",
                        "icon": "https://assets.leetcode.com/static_assets/marketing/2023.png",
                        "displayName": "Annual Badge 2023",
                        "creationDate": "2023-01-01T00:00:00Z"
                    },
                    "upcomingBadges": [],
                    "submitStats": {
                        "acSubmissionNum": [
                            {"difficulty": "All", "count": 150, "submissions": 300},
                            {"difficulty": "Easy", "count": 80, "submissions": 120},
                            {"difficulty": "Medium", "count": 50, "submissions": 120},
                            {"difficulty": "Hard", "count": 20, "submissions": 60}
                        ]
                    },
                    "submissionCalendar": json.dumps({
                        str(int((datetime.now() - timedelta(days=i)).timestamp())): i % 5 + 1
                        for i in range(365)
                    })
                }
            }
        }
    
    @staticmethod
    def user_submissions_response(username: str = "testuser", limit: int = 20) -> Dict[str, Any]:
        """Mock response for user submissions query."""
        submissions = []
        for i in range(min(limit, 20)):
            submissions.append({
                "id": f"submission_{i}",
                "title": f"Problem {i + 1}",
                "titleSlug": f"problem-{i + 1}",
                "timestamp": str(int((datetime.now() - timedelta(days=i)).timestamp())),
                "statusDisplay": "Accepted" if i % 3 != 0 else "Wrong Answer",
                "lang": "python3",
                "runtime": f"{100 + i * 10} ms",
                "memory": f"{15 + i * 0.1} MB"
            })
        
        return {
            "data": {
                "recentSubmissionList": submissions
            }
        }
    
    @staticmethod
    def daily_problem_response() -> Dict[str, Any]:
        """Mock response for daily problem query."""
        return {
            "data": {
                "activeDailyCodingChallengeQuestion": {
                    "date": datetime.now().strftime("%Y-%m-%d"),
                    "link": "/problems/two-sum/",
                    "question": {
                        "questionId": "1",
                        "questionFrontendId": "1",
                        "title": "Two Sum",
                        "titleSlug": "two-sum",
                        "content": "<p>Given an array of integers <code>nums</code> and an integer <code>target</code>, return <em>indices of the two numbers such that they add up to <code>target</code></em>.</p>",
                        "difficulty": "Easy",
                        "likes": 45000,
                        "dislikes": 1500,
                        "isPaidOnly": False,
                        "topicTags": [
                            {"name": "Array", "slug": "array", "translatedName": None},
                            {"name": "Hash Table", "slug": "hash-table", "translatedName": None}
                        ],
                        "codeSnippets": [
                            {
                                "lang": "Python3",
                                "langSlug": "python3",
                                "code": "class Solution:\n    def twoSum(self, nums: List[int], target: int) -> List[int]:\n        "
                            }
                        ],
                        "hints": ["Use a hash map to store the complement of each number."],
                        "similarQuestions": "[{\"title\": \"3Sum\", \"titleSlug\": \"3sum\", \"difficulty\": \"Medium\", \"translatedTitle\": null}]",
                        "exampleTestcases": "nums = [2,7,11,15], target = 9\nnums = [3,2,4], target = 6"
                    }
                }
            }
        }
    
    @staticmethod
    def problem_list_response(limit: int = 50, skip: int = 0) -> Dict[str, Any]:
        """Mock response for problem list query."""
        problems = []
        for i in range(skip, skip + limit):
            difficulty = ["Easy", "Medium", "Hard"][i % 3]
            problems.append({
                "questionId": str(i + 1),
                "questionFrontendId": str(i + 1),
                "title": f"Problem {i + 1}",
                "titleSlug": f"problem-{i + 1}",
                "difficulty": difficulty,
                "likes": 1000 + i * 10,
                "dislikes": 50 + i,
                "isPaidOnly": i % 10 == 0,
                "topicTags": [
                    {"name": "Array", "slug": "array"},
                    {"name": "Dynamic Programming", "slug": "dynamic-programming"}
                ]
            })
        
        return {
            "data": {
                "problemsetQuestionList": {
                    "total": 3000,
                    "questions": problems
                }
            }
        }
    
    @staticmethod
    def contest_list_response() -> Dict[str, Any]:
        """Mock response for contest list query."""
        return {
            "data": {
                "allContests": [
                    {
                        "title": "Weekly Contest 380",
                        "titleSlug": "weekly-contest-380",
                        "startTime": int((datetime.now() + timedelta(days=7)).timestamp()),
                        "duration": 5400,  # 90 minutes
                        "isVirtual": False
                    },
                    {
                        "title": "Biweekly Contest 120",
                        "titleSlug": "biweekly-contest-120",
                        "startTime": int((datetime.now() + timedelta(days=14)).timestamp()),
                        "duration": 5400,
                        "isVirtual": False
                    }
                ]
            }
        }
    
    @staticmethod
    def error_response(error_message: str = "GraphQL error") -> Dict[str, Any]:
        """Mock error response from LeetCode API."""
        return {
            "errors": [
                {
                    "message": error_message,
                    "locations": [{"line": 1, "column": 1}],
                    "path": ["query"]
                }
            ]
        }
    
    @staticmethod
    def empty_response() -> Dict[str, Any]:
        """Mock empty response from LeetCode API."""
        return {"data": None}
    
    @staticmethod
    def malformed_response() -> str:
        """Mock malformed response (invalid JSON)."""
        return "Invalid JSON response"
    
    @staticmethod
    def timeout_response() -> None:
        """Mock timeout response (no response)."""
        return None


# Convenience functions for common test scenarios
def get_user_profile_mock(username: str = "testuser") -> Dict[str, Any]:
    """Get mock user profile response."""
    return LeetCodeMockResponses.user_profile_response(username)


def get_daily_problem_mock() -> Dict[str, Any]:
    """Get mock daily problem response."""
    return LeetCodeMockResponses.daily_problem_response()


def get_problem_list_mock(limit: int = 50, skip: int = 0) -> Dict[str, Any]:
    """Get mock problem list response."""
    return LeetCodeMockResponses.problem_list_response(limit, skip)


def get_contest_list_mock() -> Dict[str, Any]:
    """Get mock contest list response."""
    return LeetCodeMockResponses.contest_list_response()


def get_error_mock(message: str = "Test error") -> Dict[str, Any]:
    """Get mock error response."""
    return LeetCodeMockResponses.error_response(message)