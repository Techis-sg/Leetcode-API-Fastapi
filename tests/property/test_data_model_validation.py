"""
Property-based tests for data model validation.

Tests Property 6: Data Transformation Correctness
Validates: Requirements 4.1
"""

import pytest
from hypothesis import given, strategies as st
from hypothesis.strategies import composite
from datetime import datetime
from typing import Dict, Any, List

from app.models.user import UserData, UserProfile, Badge, SubmissionStats
from app.models.problem import Problem, DailyProblem, TopicTag, CodeSnippet
from app.models.contest import Contest, ContestRanking, ContestHistory
from app.formatters.user_formatter import UserDataFormatter
from app.formatters.problem_formatter import ProblemDataFormatter
from app.formatters.contest_formatter import ContestDataFormatter


# Strategy generators for creating test data
@composite
def user_profile_data(draw):
    """Generate realistic user profile data."""
    return {
        "realName": draw(st.one_of(st.none(), st.text(min_size=1, max_size=50))),
        "userAvatar": draw(st.text(min_size=1, max_size=200)),
        "birthday": draw(st.one_of(st.none(), st.text(min_size=1, max_size=20))),
        "ranking": draw(st.integers(min_value=0, max_value=1000000)),
        "reputation": draw(st.integers(min_value=0, max_value=100000)),
        "websites": draw(st.lists(st.text(min_size=1, max_size=100), max_size=5)),
        "countryName": draw(st.one_of(st.none(), st.text(min_size=1, max_size=50))),
        "company": draw(st.one_of(st.none(), st.text(min_size=1, max_size=100))),
        "school": draw(st.one_of(st.none(), st.text(min_size=1, max_size=100))),
        "skillTags": draw(st.lists(st.text(min_size=1, max_size=30), max_size=10)),
        "aboutMe": draw(st.one_of(st.none(), st.text(min_size=1, max_size=500)))
    }


@composite
def badge_data(draw):
    """Generate realistic badge data."""
    return {
        "name": draw(st.text(min_size=1, max_size=50)),
        "icon": draw(st.text(min_size=1, max_size=200)),
        "displayName": draw(st.one_of(st.none(), st.text(min_size=1, max_size=50))),
        "creationDate": draw(st.one_of(st.none(), st.integers(min_value=1000000000, max_value=2000000000)))
    }


@composite
def submission_stats_data(draw):
    """Generate realistic submission statistics data."""
    return {
        "difficulty": draw(st.sampled_from(["Easy", "Medium", "Hard"])),
        "count": draw(st.integers(min_value=0, max_value=1000)),
        "submissions": draw(st.integers(min_value=0, max_value=5000))
    }


@composite
def user_data_raw(draw):
    """Generate complete raw user data from LeetCode API."""
    profile = draw(user_profile_data())
    badges = draw(st.lists(badge_data(), max_size=5))
    active_badge = draw(st.one_of(st.none(), badge_data()))
    upcoming_badges = draw(st.lists(badge_data(), max_size=3))
    
    # Generate submission stats
    total_stats = draw(st.lists(submission_stats_data(), max_size=3))
    ac_stats = draw(st.lists(submission_stats_data(), max_size=3))
    
    return {
        "matchedUser": {
            "username": draw(st.text(min_size=1, max_size=30)),
            "githubUrl": draw(st.one_of(st.none(), st.text(min_size=1, max_size=200))),
            "twitterUrl": draw(st.one_of(st.none(), st.text(min_size=1, max_size=200))),
            "linkedinUrl": draw(st.one_of(st.none(), st.text(min_size=1, max_size=200))),
            "profile": profile,
            "badges": badges,
            "activeBadge": active_badge,
            "upcomingBadges": upcoming_badges,
            "submitStats": {
                "totalSubmissionNum": total_stats,
                "acSubmissionNum": ac_stats
            },
            "submissionCalendar": draw(st.one_of(st.none(), st.text(min_size=1, max_size=1000)))
        }
    }


@composite
def topic_tag_data(draw):
    """Generate realistic topic tag data."""
    return {
        "name": draw(st.text(min_size=1, max_size=50)),
        "slug": draw(st.text(min_size=1, max_size=50)),
        "translatedName": draw(st.one_of(st.none(), st.text(min_size=1, max_size=50)))
    }


@composite
def code_snippet_data(draw):
    """Generate realistic code snippet data."""
    return {
        "lang": draw(st.text(min_size=1, max_size=20)),
        "langSlug": draw(st.text(min_size=1, max_size=20)),
        "code": draw(st.text(min_size=1, max_size=500))
    }


@composite
def problem_data_raw(draw):
    """Generate complete raw problem data from LeetCode API."""
    similar_questions_list = draw(st.lists(st.dictionaries(st.text(), st.text()), max_size=3))
    # Convert to JSON string as expected by the formatter
    similar_questions_str = ""
    if similar_questions_list:
        import json
        similar_questions_str = json.dumps(similar_questions_list)
    
    return {
        "question": {
            "questionId": draw(st.integers(min_value=1, max_value=10000)),
            "questionFrontendId": draw(st.integers(min_value=1, max_value=10000)),
            "title": draw(st.text(min_size=1, max_size=100)),
            "titleSlug": draw(st.text(min_size=1, max_size=100)),
            "content": draw(st.text(min_size=1, max_size=5000)),
            "difficulty": draw(st.sampled_from(["Easy", "Medium", "Hard"])),
            "likes": draw(st.integers(min_value=0, max_value=10000)),
            "dislikes": draw(st.integers(min_value=0, max_value=1000)),
            "isPaidOnly": draw(st.booleans()),
            "topicTags": draw(st.lists(topic_tag_data(), max_size=5)),
            "codeSnippets": draw(st.lists(code_snippet_data(), max_size=10)),
            "hints": draw(st.lists(st.text(min_size=1, max_size=200), max_size=5)),
            "similarQuestions": similar_questions_str,
            "exampleTestcases": draw(st.one_of(st.none(), st.text(min_size=1, max_size=1000)))
        }
    }


@composite
def contest_data_raw(draw):
    """Generate complete raw contest data from LeetCode API."""
    return {
        "contestId": draw(st.integers(min_value=1, max_value=1000)),
        "title": draw(st.text(min_size=1, max_size=100)),
        "titleSlug": draw(st.text(min_size=1, max_size=100)),
        "startTime": draw(st.integers(min_value=1000000000, max_value=2000000000)),
        "duration": draw(st.integers(min_value=3600, max_value=14400)),  # 1-4 hours
        "isVirtual": draw(st.booleans()),
        "isPrivate": draw(st.booleans()),
        "description": draw(st.one_of(st.none(), st.text(min_size=1, max_size=500))),
        "cardImg": draw(st.one_of(st.none(), st.text(min_size=1, max_size=200))),
        "originStartTime": draw(st.one_of(st.none(), st.integers(min_value=1000000000, max_value=2000000000)))
    }


class TestDataModelValidation:
    """Property-based tests for data model validation."""

    @given(user_data_raw())
    def test_user_data_transformation_preserves_all_fields(self, raw_user_data: Dict[str, Any]):
        """
        Feature: leetcode-fastapi-migration, Property 6: Data Transformation Correctness
        
        For any raw LeetCode user API response, the data formatter should transform it 
        into valid UserData models without data loss.
        """
        formatter = UserDataFormatter()
        
        # Transform raw data to UserData model
        user_data = formatter.format_user_data(raw_user_data)
        
        # Verify the transformation preserves essential data
        matched_user = raw_user_data["matchedUser"]
        
        # Check basic fields are preserved
        assert user_data.username == matched_user["username"]
        assert user_data.github_url == matched_user.get("githubUrl")
        assert user_data.twitter_url == matched_user.get("twitterUrl")
        assert user_data.linkedin_url == matched_user.get("linkedinUrl")
        
        # Check profile data is preserved
        profile_data = matched_user["profile"]
        assert user_data.profile.real_name == profile_data.get("realName")
        assert user_data.profile.user_avatar == profile_data["userAvatar"]
        assert user_data.profile.ranking == profile_data["ranking"]
        assert user_data.profile.reputation == profile_data["reputation"]
        assert user_data.profile.websites == profile_data.get("websites", [])
        
        # Check badges are preserved
        assert len(user_data.badges) == len(matched_user.get("badges", []))
        assert len(user_data.upcoming_badges) == len(matched_user.get("upcomingBadges", []))
        
        # Check submission stats structure is preserved
        submit_stats = matched_user.get("submitStats", {})
        for stat_type in ["totalSubmissionNum", "acSubmissionNum"]:
            if stat_type in submit_stats:
                assert stat_type in user_data.submit_stats
                assert len(user_data.submit_stats[stat_type]) == len(submit_stats[stat_type])

    @given(problem_data_raw())
    def test_problem_data_transformation_preserves_all_fields(self, raw_problem_data: Dict[str, Any]):
        """
        Feature: leetcode-fastapi-migration, Property 6: Data Transformation Correctness
        
        For any raw LeetCode problem API response, the data formatter should transform it 
        into valid Problem models without data loss.
        """
        formatter = ProblemDataFormatter()
        
        # Transform raw data to Problem model
        problem = formatter.format_problem(raw_problem_data)
        
        # Verify the transformation preserves essential data
        question_data = raw_problem_data["question"]
        
        # Check basic fields are preserved
        assert problem.question_id == question_data["questionId"]
        assert problem.question_frontend_id == question_data["questionFrontendId"]
        assert problem.title == question_data["title"]
        assert problem.title_slug == question_data["titleSlug"]
        assert problem.content == question_data["content"]
        assert problem.difficulty == question_data["difficulty"]
        assert problem.likes == question_data["likes"]
        assert problem.dislikes == question_data["dislikes"]
        assert problem.is_paid_only == question_data["isPaidOnly"]
        
        # Check arrays are preserved
        assert len(problem.topic_tags) == len(question_data.get("topicTags", []))
        assert len(problem.code_snippets) == len(question_data.get("codeSnippets", []))
        assert len(problem.hints) == len(question_data.get("hints", []))
        
        # Check similar questions (JSON string gets parsed to list)
        similar_questions_str = question_data.get("similarQuestions", "")
        if similar_questions_str:
            import json
            try:
                expected_similar = json.loads(similar_questions_str)
                assert len(problem.similar_questions) == len(expected_similar)
            except (json.JSONDecodeError, TypeError):
                assert len(problem.similar_questions) == 0
        else:
            assert len(problem.similar_questions) == 0
        
        # Check optional fields
        assert problem.example_testcases == question_data.get("exampleTestcases")

    @given(contest_data_raw())
    def test_contest_data_transformation_preserves_all_fields(self, raw_contest_data: Dict[str, Any]):
        """
        Feature: leetcode-fastapi-migration, Property 6: Data Transformation Correctness
        
        For any raw LeetCode contest API response, the data formatter should transform it 
        into valid Contest models without data loss.
        """
        formatter = ContestDataFormatter()
        
        # Transform raw data to Contest model
        contest = formatter._format_contest(raw_contest_data)
        
        # Verify the transformation preserves essential data
        assert contest.contest_id == raw_contest_data["contestId"]
        assert contest.title == raw_contest_data["title"]
        assert contest.title_slug == raw_contest_data["titleSlug"]
        assert contest.duration == raw_contest_data["duration"]
        assert contest.is_virtual == raw_contest_data["isVirtual"]
        assert contest.is_private == raw_contest_data["isPrivate"]
        assert contest.description == raw_contest_data.get("description")
        assert contest.card_img == raw_contest_data.get("cardImg")
        
        # Check datetime conversion
        expected_start_time = datetime.fromtimestamp(raw_contest_data["startTime"])
        assert contest.start_time == expected_start_time
        
        if raw_contest_data.get("originStartTime"):
            expected_origin_time = datetime.fromtimestamp(raw_contest_data["originStartTime"])
            assert contest.origin_start_time == expected_origin_time

    @given(st.dictionaries(st.text(), st.one_of(st.none(), st.text(), st.booleans())))
    def test_model_validation_handles_missing_fields_gracefully(self, incomplete_data: Dict[str, Any]):
        """
        Feature: leetcode-fastapi-migration, Property 6: Data Transformation Correctness
        
        For any LeetCode response with missing or null fields, the data formatter should 
        handle it gracefully without crashing.
        """
        formatter = UserDataFormatter()
        
        # Test with incomplete/malformed data
        try:
            # This should either succeed with default values or raise a clear ValueError
            user_data = formatter.format_user_data({"matchedUser": incomplete_data})
            
            # If it succeeds, verify the model is valid
            assert isinstance(user_data, UserData)
            assert hasattr(user_data, 'username')
            assert hasattr(user_data, 'profile')
            
        except (ValueError, TypeError) as e:
            # Expected behavior for truly invalid data
            assert any(keyword in str(e).lower() for keyword in ["user data", "required", "validation", "missing"])
        except Exception as e:
            # Should not raise unexpected exceptions
            pytest.fail(f"Unexpected exception type: {type(e).__name__}: {e}")

    @given(user_data_raw())
    def test_user_data_model_serialization_roundtrip(self, raw_user_data: Dict[str, Any]):
        """
        Feature: leetcode-fastapi-migration, Property 6: Data Transformation Correctness
        
        For any valid UserData model, serializing to dict and back should preserve all data.
        """
        formatter = UserDataFormatter()
        
        # Transform and serialize
        user_data = formatter.format_user_data(raw_user_data)
        serialized = user_data.model_dump()
        
        # Deserialize back to model
        reconstructed = UserData.model_validate(serialized)
        
        # Verify round-trip preservation
        assert reconstructed.username == user_data.username
        assert reconstructed.profile.ranking == user_data.profile.ranking
        assert reconstructed.profile.reputation == user_data.profile.reputation
        assert len(reconstructed.badges) == len(user_data.badges)
        assert reconstructed.submission_calendar == user_data.submission_calendar

    @given(problem_data_raw())
    def test_problem_data_model_serialization_roundtrip(self, raw_problem_data: Dict[str, Any]):
        """
        Feature: leetcode-fastapi-migration, Property 6: Data Transformation Correctness
        
        For any valid Problem model, serializing to dict and back should preserve all data.
        """
        formatter = ProblemDataFormatter()
        
        # Transform and serialize
        problem = formatter.format_problem(raw_problem_data)
        serialized = problem.model_dump()
        
        # Deserialize back to model
        reconstructed = Problem.model_validate(serialized)
        
        # Verify round-trip preservation
        assert reconstructed.question_id == problem.question_id
        assert reconstructed.title == problem.title
        assert reconstructed.difficulty == problem.difficulty
        assert len(reconstructed.topic_tags) == len(problem.topic_tags)
        assert len(reconstructed.code_snippets) == len(problem.code_snippets)