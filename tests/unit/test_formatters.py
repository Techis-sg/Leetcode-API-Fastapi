"""
Unit tests for data formatters.
"""

import pytest
from datetime import datetime
from app.formatters.user_formatter import UserDataFormatter
from app.formatters.problem_formatter import ProblemDataFormatter
from app.formatters.contest_formatter import ContestDataFormatter
from app.models.user import UserData, Badge
from app.models.problem import Problem, DailyProblem
from app.models.contest import Contest


class TestUserDataFormatter:
    """Test cases for UserDataFormatter."""

    def test_format_user_data_basic(self):
        """Test basic user data formatting."""
        formatter = UserDataFormatter()
        
        raw_data = {
            "matchedUser": {
                "username": "testuser",
                "githubUrl": "https://github.com/testuser",
                "twitterUrl": None,
                "linkedinUrl": None,
                "profile": {
                    "realName": "Test User",
                    "userAvatar": "https://example.com/avatar.jpg",
                    "birthday": None,
                    "ranking": 12345,
                    "reputation": 100,
                    "websites": [],
                    "countryName": "United States",
                    "company": "Test Company",
                    "school": None,
                    "skillTags": ["python", "algorithms"],
                    "aboutMe": "I love coding!"
                },
                "badges": [],
                "activeBadge": None,
                "upcomingBadges": [],
                "submitStats": {
                    "totalSubmissionNum": [
                        {"difficulty": "Easy", "count": 50, "submissions": 75},
                        {"difficulty": "Medium", "count": 30, "submissions": 60}
                    ],
                    "acSubmissionNum": [
                        {"difficulty": "Easy", "count": 40, "submissions": 50},
                        {"difficulty": "Medium", "count": 20, "submissions": 30}
                    ]
                },
                "submissionCalendar": '{"1640995200": 1, "1641081600": 2}'
            }
        }
        
        result = formatter.format_user_data(raw_data)
        
        assert isinstance(result, UserData)
        assert result.username == "testuser"
        assert result.github_url == "https://github.com/testuser"
        assert result.profile.real_name == "Test User"
        assert result.profile.ranking == 12345
        assert result.profile.company == "Test Company"
        assert len(result.submit_stats["totalSubmissionNum"]) == 2
        assert len(result.submit_stats["acSubmissionNum"]) == 2

    def test_format_user_data_missing_user(self):
        """Test handling of missing user data."""
        formatter = UserDataFormatter()
        
        raw_data = {}
        
        with pytest.raises(ValueError, match="No user data found in response"):
            formatter.format_user_data(raw_data)

    def test_format_badge_with_creation_date(self):
        """Test badge formatting with creation date."""
        formatter = UserDataFormatter()
        
        badge_data = {
            "name": "Test Badge",
            "displayName": "Test Badge Display",
            "icon": "https://example.com/badge.png",
            "creationDate": "1640995200"  # Unix timestamp
        }
        
        result = formatter._format_badge(badge_data)
        
        assert isinstance(result, Badge)
        assert result.name == "Test Badge"
        assert result.display_name == "Test Badge Display"
        assert result.icon == "https://example.com/badge.png"
        assert isinstance(result.creation_date, datetime)

    def test_format_recent_submissions(self):
        """Test recent submissions formatting."""
        formatter = UserDataFormatter()
        
        submissions_data = [
            {
                "title": "Two Sum",
                "titleSlug": "two-sum",
                "timestamp": "1640995200",
                "statusDisplay": "Accepted",
                "lang": "python3"
            },
            {
                "title": "Add Two Numbers",
                "titleSlug": "add-two-numbers",
                "timestamp": "1640995300",
                "statusDisplay": "Wrong Answer",
                "lang": "java"
            }
        ]
        
        result = formatter.format_recent_submissions(submissions_data)
        
        assert len(result) == 2
        assert result[0]["title"] == "Two Sum"
        assert result[0]["statusDisplay"] == "Accepted"
        assert result[1]["lang"] == "java"


class TestProblemDataFormatter:
    """Test cases for ProblemDataFormatter."""

    def test_format_daily_problem(self):
        """Test daily problem formatting."""
        formatter = ProblemDataFormatter()
        
        raw_data = {
            "activeDailyCodingChallengeQuestion": {
                "date": "2024-01-22",
                "link": "/problems/two-sum/",
                "question": {
                    "questionId": "1",
                    "questionFrontendId": "1",
                    "title": "Two Sum",
                    "titleSlug": "two-sum",
                    "content": "<p>Given an array of integers...</p>",
                    "difficulty": "Easy",
                    "likes": 1000,
                    "dislikes": 50,
                    "isPaidOnly": False,
                    "topicTags": [
                        {"name": "Array", "slug": "array", "translatedName": None},
                        {"name": "Hash Table", "slug": "hash-table", "translatedName": None}
                    ],
                    "codeSnippets": [
                        {"lang": "Python3", "langSlug": "python3", "code": "class Solution:\n    def twoSum(self, nums, target):"}
                    ],
                    "hints": ["Use a hash map"],
                    "similarQuestions": "[]",
                    "exampleTestcases": "[2,7,11,15]\n9"
                }
            }
        }
        
        result = formatter.format_daily_problem(raw_data)
        
        assert isinstance(result, DailyProblem)
        assert result.date == "2024-01-22"
        assert result.link == "/problems/two-sum/"
        assert isinstance(result.question, Problem)
        assert result.question.title == "Two Sum"
        assert result.question.difficulty == "Easy"
        assert len(result.question.topic_tags) == 2
        assert len(result.question.code_snippets) == 1

    def test_format_problem_missing_data(self):
        """Test handling of missing daily problem data."""
        formatter = ProblemDataFormatter()
        
        raw_data = {}
        
        with pytest.raises(ValueError, match="No daily problem data found in response"):
            formatter.format_daily_problem(raw_data)

    def test_format_problem_list(self):
        """Test problem list formatting."""
        formatter = ProblemDataFormatter()
        
        raw_data = {
            "problemsetQuestionList": {
                "total": 2500,
                "questions": [
                    {
                        "acRate": 49.5,
                        "difficulty": "Easy",
                        "freqBar": None,
                        "questionFrontendId": "1",
                        "isFavor": False,
                        "isPaidOnly": False,
                        "status": "ac",
                        "title": "Two Sum",
                        "titleSlug": "two-sum",
                        "topicTags": [
                            {"name": "Array", "slug": "array"}
                        ],
                        "hasSolution": True,
                        "hasVideoSolution": False
                    }
                ]
            }
        }
        
        result = formatter.format_problem_list(raw_data)
        
        assert result["total"] == 2500
        assert len(result["questions"]) == 1
        assert result["questions"][0]["title"] == "Two Sum"
        assert result["questions"][0]["difficulty"] == "Easy"
        assert result["questions"][0]["acRate"] == 49.5


class TestContestDataFormatter:
    """Test cases for ContestDataFormatter."""

    def test_format_all_contests(self):
        """Test all contests formatting."""
        formatter = ContestDataFormatter()
        
        raw_data = {
            "allContests": [
                {
                    "contestId": 123,
                    "title": "Weekly Contest 123",
                    "titleSlug": "weekly-contest-123",
                    "startTime": 1640995200,  # Unix timestamp
                    "duration": 5400,  # 90 minutes in seconds
                    "isVirtual": False,
                    "isPrivate": False,
                    "description": "Weekly contest description",
                    "cardImg": None,
                    "originStartTime": None
                }
            ]
        }
        
        result = formatter.format_all_contests(raw_data)
        
        assert len(result) == 1
        assert isinstance(result[0], Contest)
        assert result[0].contest_id == 123
        assert result[0].title == "Weekly Contest 123"
        assert result[0].duration == 5400
        assert isinstance(result[0].start_time, datetime)

    def test_format_contest_ranking(self):
        """Test contest ranking formatting."""
        formatter = ContestDataFormatter()
        
        raw_data = {
            "userContestRanking": {
                "attendedContestsCount": 25,
                "rating": 1500,
                "globalRanking": 12345,
                "totalParticipants": 50000,
                "topPercentage": 25.0,
                "badge": {"name": "Knight"}
            },
            "userContestRankingHistory": [
                {
                    "attended": True,
                    "rating": 1500,
                    "ranking": 100,
                    "trendDirection": "up",
                    "problemsSolved": 3,
                    "totalProblems": 4,
                    "finishTimeInSeconds": 4500,
                    "contest": {
                        "title": "Weekly Contest 123",
                        "startTime": 1640995200
                    }
                }
            ]
        }
        
        result = formatter.format_contest_ranking(raw_data)
        
        assert result["userContestRanking"]["attendedContestsCount"] == 25
        assert result["userContestRanking"]["rating"] == 1500
        assert len(result["userContestRankingHistory"]) == 1
        assert result["userContestRankingHistory"][0]["problemsSolved"] == 3

    def test_parse_timestamp_various_formats(self):
        """Test timestamp parsing with various formats."""
        formatter = ContestDataFormatter()
        
        # Test Unix timestamp (int)
        result1 = formatter._parse_timestamp(1640995200)
        assert isinstance(result1, datetime)
        
        # Test Unix timestamp (string)
        result2 = formatter._parse_timestamp("1640995200")
        assert isinstance(result2, datetime)
        
        # Test datetime object
        dt = datetime.now()
        result3 = formatter._parse_timestamp(dt)
        assert result3 == dt
        
        # Test invalid input
        result4 = formatter._parse_timestamp("invalid")
        assert isinstance(result4, datetime)  # Should return current time
        
        # Test None input
        result5 = formatter._parse_timestamp(None)
        assert isinstance(result5, datetime)  # Should return current time

    def test_format_upcoming_contests(self):
        """Test upcoming contests filtering and formatting."""
        formatter = ContestDataFormatter()
        
        # Create test data with past and future contests
        future_timestamp = int(datetime.now().timestamp()) + 86400  # 1 day in future
        past_timestamp = int(datetime.now().timestamp()) - 86400   # 1 day in past
        
        raw_data = {
            "allContests": [
                {
                    "contestId": 1,
                    "title": "Past Contest",
                    "titleSlug": "past-contest",
                    "startTime": past_timestamp,
                    "duration": 5400,
                    "isVirtual": False,
                    "isPrivate": False
                },
                {
                    "contestId": 2,
                    "title": "Future Contest",
                    "titleSlug": "future-contest", 
                    "startTime": future_timestamp,
                    "duration": 5400,
                    "isVirtual": False,
                    "isPrivate": False
                }
            ]
        }
        
        result = formatter.format_upcoming_contests(raw_data)
        
        # Should only return future contests
        assert len(result) == 1
        assert result[0]["title"] == "Future Contest"
        assert result[0]["titleSlug"] == "future-contest"


class TestFormatterRealDataTransformation:
    """Test formatters with realistic LeetCode API response data."""

    def test_user_formatter_real_leetcode_response(self):
        """Test user formatter with realistic LeetCode API response structure."""
        formatter = UserDataFormatter()
        
        # Realistic LeetCode user API response structure
        real_response = {
            "matchedUser": {
                "username": "leetcode_user",
                "githubUrl": "https://github.com/leetcode_user",
                "twitterUrl": "https://twitter.com/leetcode_user",
                "linkedinUrl": "https://linkedin.com/in/leetcode_user",
                "profile": {
                    "realName": "John Doe",
                    "userAvatar": "https://assets.leetcode.com/users/avatars/avatar_1640995200.png",
                    "birthday": "1990-01-01",
                    "ranking": 15432,
                    "reputation": 2847,
                    "websites": ["https://johndoe.dev", "https://blog.johndoe.com"],
                    "countryName": "United States",
                    "company": "Google",
                    "school": "Stanford University",
                    "skillTags": ["Dynamic Programming", "Graph", "Tree", "Array"],
                    "aboutMe": "Software Engineer passionate about algorithms and data structures."
                },
                "badges": [
                    {
                        "name": "Annual Badge 2023",
                        "displayName": "Annual Badge 2023",
                        "icon": "https://assets.leetcode.com/static_assets/marketing/2023_50.png",
                        "creationDate": "1672531200"
                    },
                    {
                        "name": "Guardian",
                        "displayName": "Guardian",
                        "icon": "https://assets.leetcode.com/static_assets/marketing/lg50.png",
                        "creationDate": "1640995200"
                    }
                ],
                "activeBadge": {
                    "name": "Guardian",
                    "displayName": "Guardian", 
                    "icon": "https://assets.leetcode.com/static_assets/marketing/lg50.png",
                    "creationDate": "1640995200"
                },
                "upcomingBadges": [
                    {
                        "name": "Knight",
                        "displayName": "Knight",
                        "icon": "https://assets.leetcode.com/static_assets/marketing/knight50.png"
                    }
                ],
                "submitStats": {
                    "totalSubmissionNum": [
                        {"difficulty": "All", "count": 1247, "submissions": 2891},
                        {"difficulty": "Easy", "count": 423, "submissions": 567},
                        {"difficulty": "Medium", "count": 612, "submissions": 1456},
                        {"difficulty": "Hard", "count": 212, "submissions": 868}
                    ],
                    "acSubmissionNum": [
                        {"difficulty": "All", "count": 1247, "submissions": 1247},
                        {"difficulty": "Easy", "count": 423, "submissions": 423},
                        {"difficulty": "Medium", "count": 612, "submissions": 612},
                        {"difficulty": "Hard", "count": 212, "submissions": 212}
                    ]
                },
                "submissionCalendar": '{"1640995200": 3, "1641081600": 5, "1641168000": 2, "1641254400": 1}'
            }
        }
        
        result = formatter.format_user_data(real_response)
        
        # Verify transformation preserves all data correctly
        assert result.username == "leetcode_user"
        assert result.github_url == "https://github.com/leetcode_user"
        assert result.twitter_url == "https://twitter.com/leetcode_user"
        assert result.linkedin_url == "https://linkedin.com/in/leetcode_user"
        
        # Verify profile data
        assert result.profile.real_name == "John Doe"
        assert result.profile.ranking == 15432
        assert result.profile.reputation == 2847
        assert result.profile.company == "Google"
        assert result.profile.school == "Stanford University"
        assert len(result.profile.websites) == 2
        assert len(result.profile.skill_tags) == 4
        
        # Verify badges
        assert len(result.badges) == 2
        assert result.badges[0].name == "Annual Badge 2023"
        assert result.active_badge.name == "Guardian"
        assert len(result.upcoming_badges) == 1
        
        # Verify submission stats
        assert len(result.submit_stats["totalSubmissionNum"]) == 4
        assert len(result.submit_stats["acSubmissionNum"]) == 4
        assert result.submit_stats["totalSubmissionNum"][0].count == 1247
        
        # Verify submission calendar
        assert result.submission_calendar is not None

    def test_problem_formatter_real_leetcode_response(self):
        """Test problem formatter with realistic LeetCode API response structure."""
        formatter = ProblemDataFormatter()
        
        # Realistic LeetCode problem API response structure
        real_response = {
            "activeDailyCodingChallengeQuestion": {
                "date": "2024-01-22",
                "link": "/problems/unique-paths/",
                "question": {
                    "questionId": "62",
                    "questionFrontendId": "62",
                    "title": "Unique Paths",
                    "titleSlug": "unique-paths",
                    "content": "<p>There is a robot on an <code>m x n</code> grid. The robot is initially located at the <strong>top-left corner</strong> (i.e., <code>grid[0][0]</code>). The robot tries to move to the <strong>bottom-right corner</strong> (i.e., <code>grid[m - 1][n - 1]</code>). The robot can only move either down or right at any point in time.</p>\n\n<p>Given the two integers <code>m</code> and <code>n</code>, return <em>the number of possible unique paths that the robot can take to reach the bottom-right corner</em>.</p>\n\n<p>The test cases are generated so that the answer will be less than or equal to <code>2 * 10<sup>9</sup></code>.</p>",
                    "difficulty": "Medium",
                    "likes": 15247,
                    "dislikes": 394,
                    "isPaidOnly": False,
                    "topicTags": [
                        {
                            "name": "Math",
                            "slug": "math",
                            "translatedName": None
                        },
                        {
                            "name": "Dynamic Programming",
                            "slug": "dynamic-programming", 
                            "translatedName": None
                        },
                        {
                            "name": "Combinatorics",
                            "slug": "combinatorics",
                            "translatedName": None
                        }
                    ],
                    "codeSnippets": [
                        {
                            "lang": "C++",
                            "langSlug": "cpp",
                            "code": "class Solution {\npublic:\n    int uniquePaths(int m, int n) {\n        \n    }\n};"
                        },
                        {
                            "lang": "Java",
                            "langSlug": "java", 
                            "code": "class Solution {\n    public int uniquePaths(int m, int n) {\n        \n    }\n}"
                        },
                        {
                            "lang": "Python3",
                            "langSlug": "python3",
                            "code": "class Solution:\n    def uniquePaths(self, m: int, n: int) -> int:\n        "
                        }
                    ],
                    "hints": [
                        "This is a classic dynamic programming problem.",
                        "Try to think about it recursively first, then optimize with memoization.",
                        "The mathematical approach uses combinations: C(m+n-2, m-1)."
                    ],
                    "similarQuestions": '[{"title": "Unique Paths II", "titleSlug": "unique-paths-ii", "difficulty": "Medium", "translatedTitle": null}, {"title": "Minimum Path Sum", "titleSlug": "minimum-path-sum", "difficulty": "Medium", "translatedTitle": null}]',
                    "exampleTestcases": "3\n7\n3\n2"
                }
            }
        }
        
        result = formatter.format_daily_problem(real_response)
        
        # Verify transformation preserves all data correctly
        assert result.date == "2024-01-22"
        assert result.link == "/problems/unique-paths/"
        
        # Verify question data
        question = result.question
        assert question.question_id == 62
        assert question.question_frontend_id == 62
        assert question.title == "Unique Paths"
        assert question.title_slug == "unique-paths"
        assert question.difficulty == "Medium"
        assert question.likes == 15247
        assert question.dislikes == 394
        assert question.is_paid_only is False
        
        # Verify topic tags
        assert len(question.topic_tags) == 3
        assert question.topic_tags[0].name == "Math"
        assert question.topic_tags[1].slug == "dynamic-programming"
        
        # Verify code snippets
        assert len(question.code_snippets) == 3
        assert question.code_snippets[0].lang == "C++"
        assert question.code_snippets[2].lang_slug == "python3"
        
        # Verify hints and similar questions
        assert len(question.hints) == 3
        assert len(question.similar_questions) == 2
        assert question.example_testcases == "3\n7\n3\n2"

    def test_contest_formatter_real_leetcode_response(self):
        """Test contest formatter with realistic LeetCode API response structure."""
        formatter = ContestDataFormatter()
        
        # Realistic LeetCode contest API response structure
        real_response = {
            "allContests": [
                {
                    "contestId": 382,
                    "title": "Weekly Contest 382",
                    "titleSlug": "weekly-contest-382",
                    "startTime": 1705824000,  # Sunday, January 21, 2024 2:30:00 AM UTC
                    "duration": 5400,  # 90 minutes
                    "isVirtual": False,
                    "isPrivate": False,
                    "description": "Join us for Weekly Contest 382! Solve algorithmic problems and compete with developers worldwide.",
                    "cardImg": "https://assets.leetcode.com/contest/weekly-contest-382/card_img_1705824000.png",
                    "originStartTime": 1705824000
                },
                {
                    "contestId": 381,
                    "title": "Biweekly Contest 122",
                    "titleSlug": "biweekly-contest-122", 
                    "startTime": 1705219200,  # Saturday, January 14, 2024 2:30:00 AM UTC
                    "duration": 5400,
                    "isVirtual": False,
                    "isPrivate": False,
                    "description": "Biweekly Contest 122 - Challenge yourself with algorithmic problems!",
                    "cardImg": None,
                    "originStartTime": None
                }
            ]
        }
        
        result = formatter.format_all_contests(real_response)
        
        # Verify transformation preserves all data correctly
        assert len(result) == 2
        
        # Verify first contest
        contest1 = result[0]
        assert contest1.contest_id == 382
        assert contest1.title == "Weekly Contest 382"
        assert contest1.title_slug == "weekly-contest-382"
        assert contest1.duration == 5400
        assert contest1.is_virtual is False
        assert contest1.is_private is False
        assert contest1.description is not None
        assert contest1.card_img is not None
        assert isinstance(contest1.start_time, datetime)
        assert isinstance(contest1.origin_start_time, datetime)
        
        # Verify second contest (with None values)
        contest2 = result[1]
        assert contest2.contest_id == 381
        assert contest2.title == "Biweekly Contest 122"
        assert contest2.card_img is None
        assert contest2.origin_start_time is None


class TestFormatterMissingNullFields:
    """Test formatters handling of missing and null fields gracefully."""

    def test_user_formatter_missing_optional_fields(self):
        """Test user formatter handles missing optional fields gracefully."""
        formatter = UserDataFormatter()
        
        # Minimal user data with many missing optional fields
        minimal_data = {
            "matchedUser": {
                "username": "minimal_user",
                "githubUrl": None,
                "twitterUrl": None,
                "linkedinUrl": None,
                "profile": {
                    "userAvatar": "",
                    "ranking": 0,
                    "reputation": 0
                    # Missing: realName, birthday, websites, countryName, company, school, skillTags, aboutMe
                },
                "badges": [],
                "activeBadge": None,
                "upcomingBadges": [],
                "submitStats": {},
                "submissionCalendar": None
            }
        }
        
        result = formatter.format_user_data(minimal_data)
        
        # Should handle missing fields gracefully with defaults
        assert result.username == "minimal_user"
        assert result.github_url is None
        assert result.twitter_url is None
        assert result.linkedin_url is None
        
        # Profile should have defaults for missing fields
        assert result.profile.real_name is None
        assert result.profile.birthday is None
        assert result.profile.websites == []
        assert result.profile.country_name is None
        assert result.profile.company is None
        assert result.profile.school is None
        assert result.profile.skill_tags == []
        assert result.profile.about_me is None
        
        # Collections should be empty but not None
        assert result.badges == []
        assert result.active_badge is None
        assert result.upcoming_badges == []
        assert result.submit_stats == {}
        assert result.submission_calendar is None

    def test_user_formatter_null_badge_creation_date(self):
        """Test user formatter handles null badge creation dates."""
        formatter = UserDataFormatter()
        
        # Badge data with various null/invalid creation dates
        badge_data_list = [
            {"name": "Badge1", "icon": "icon1.png", "creationDate": None},
            {"name": "Badge2", "icon": "icon2.png", "creationDate": ""},
            {"name": "Badge3", "icon": "icon3.png", "creationDate": "invalid_date"},
            {"name": "Badge4", "icon": "icon4.png"}  # Missing creationDate
        ]
        
        for badge_data in badge_data_list:
            result = formatter._format_badge(badge_data)
            assert result is not None
            assert result.name == badge_data["name"]
            assert result.creation_date is None  # Should be None for invalid dates

    def test_problem_formatter_missing_optional_fields(self):
        """Test problem formatter handles missing optional fields gracefully."""
        formatter = ProblemDataFormatter()
        
        # Minimal problem data with missing optional fields
        minimal_data = {
            "activeDailyCodingChallengeQuestion": {
                "date": "2024-01-22",
                "link": "/problems/test/",
                "question": {
                    "questionId": "1",
                    "questionFrontendId": "1", 
                    "title": "Test Problem",
                    "titleSlug": "test-problem",
                    "content": "Test content",
                    "difficulty": "Easy",
                    "likes": 0,
                    "dislikes": 0,
                    "isPaidOnly": False
                    # Missing: topicTags, codeSnippets, hints, similarQuestions, exampleTestcases
                }
            }
        }
        
        result = formatter.format_daily_problem(minimal_data)
        
        # Should handle missing fields gracefully with defaults
        assert result.question.title == "Test Problem"
        assert result.question.topic_tags == []
        assert result.question.code_snippets == []
        assert result.question.hints == []
        assert result.question.similar_questions == []
        assert result.question.example_testcases is None

    def test_problem_formatter_invalid_similar_questions_json(self):
        """Test problem formatter handles invalid similar questions JSON."""
        formatter = ProblemDataFormatter()
        
        # Test various invalid JSON formats
        invalid_json_cases = [
            "",  # Empty string
            "invalid json",  # Invalid JSON
            "null",  # Null value
            "[invalid json}",  # Malformed JSON
            '{"not": "a list"}',  # Valid JSON but not a list
            None  # None value
        ]
        
        for invalid_json in invalid_json_cases:
            result = formatter._format_similar_questions(invalid_json)
            assert result == []  # Should return empty list for invalid JSON

    def test_contest_formatter_missing_optional_fields(self):
        """Test contest formatter handles missing optional fields gracefully."""
        formatter = ContestDataFormatter()
        
        # Minimal contest data with missing optional fields
        minimal_contest = {
            "contestId": 1,
            "title": "Test Contest",
            "titleSlug": "test-contest",
            "startTime": 1640995200,
            "duration": 5400,
            "isVirtual": False,
            "isPrivate": False
            # Missing: description, cardImg, originStartTime
        }
        
        result = formatter._format_contest(minimal_contest)
        
        # Should handle missing fields gracefully with defaults
        assert result.contest_id == 1
        assert result.title == "Test Contest"
        assert result.description is None
        assert result.card_img is None
        assert result.origin_start_time is None

    def test_contest_formatter_invalid_timestamps(self):
        """Test contest formatter handles invalid timestamps gracefully."""
        formatter = ContestDataFormatter()
        
        # Test various invalid timestamp formats
        invalid_timestamps = [
            None,
            "",
            "not_a_number",
            -1,  # Negative timestamp
            "2024-13-45",  # Invalid date
            [],  # Wrong type
            {}   # Wrong type
        ]
        
        for invalid_ts in invalid_timestamps:
            result = formatter._parse_timestamp(invalid_ts)
            assert isinstance(result, datetime)  # Should always return a datetime object

    def test_user_formatter_empty_submit_stats(self):
        """Test user formatter handles empty or missing submit stats."""
        formatter = UserDataFormatter()
        
        # Test with completely empty submit stats
        empty_stats = {}
        result = formatter._format_submit_stats(empty_stats)
        assert result == {}
        
        # Test with partial submit stats
        partial_stats = {
            "totalSubmissionNum": [
                {"difficulty": "Easy", "count": 10, "submissions": 15}
            ]
            # Missing acSubmissionNum
        }
        result = formatter._format_submit_stats(partial_stats)
        assert "totalSubmissionNum" in result
        assert len(result["totalSubmissionNum"]) == 1
        assert "acSubmissionNum" not in result

    def test_problem_formatter_empty_problem_list(self):
        """Test problem formatter handles empty problem list gracefully."""
        formatter = ProblemDataFormatter()
        
        # Empty problem list response
        empty_response = {
            "problemsetQuestionList": {
                "total": 0,
                "questions": []
            }
        }
        
        result = formatter.format_problem_list(empty_response)
        
        assert result["total"] == 0
        assert result["questions"] == []

    def test_contest_formatter_empty_contest_list(self):
        """Test contest formatter handles empty contest list gracefully."""
        formatter = ContestDataFormatter()
        
        # Empty contest list response
        empty_response = {
            "allContests": []
        }
        
        result = formatter.format_all_contests(empty_response)
        
        assert result == []