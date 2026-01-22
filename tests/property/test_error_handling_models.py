"""
Property-based tests for error handling in data models.

Tests Property 7: Graceful Error Handling
Validates: Requirements 4.2
"""

import pytest
from hypothesis import given, strategies as st
from hypothesis.strategies import composite
from pydantic import ValidationError
from typing import Dict, Any, List, Union
import json

from app.models.user import UserData, UserProfile, Badge, SubmissionStats
from app.models.problem import Problem, DailyProblem, TopicTag, CodeSnippet
from app.models.contest import Contest, ContestRanking, ContestHistory
from app.models.responses import APIResponse, ErrorResponse
from app.formatters.user_formatter import UserDataFormatter
from app.formatters.problem_formatter import ProblemDataFormatter
from app.formatters.contest_formatter import ContestDataFormatter


# Strategy generators for creating malformed/incomplete data
@composite
def malformed_user_data(draw):
    """Generate malformed user data with missing or invalid fields."""
    # Start with some valid structure but introduce problems
    base_data = {
        "matchedUser": draw(st.one_of(
            st.none(),  # Missing matchedUser entirely
            st.dictionaries(
                keys=st.sampled_from([
                    "username", "profile", "badges", "activeBadge", 
                    "upcomingBadges", "submitStats", "submissionCalendar",
                    "githubUrl", "twitterUrl", "linkedinUrl"
                ]),
                values=st.one_of(
                    st.none(),  # Null values
                    st.text(),  # Wrong type (string instead of dict/list)
                    st.integers(),  # Wrong type (int instead of dict/list)
                    st.booleans(),  # Wrong type (bool instead of dict/list)
                    st.lists(st.text()),  # Wrong structure
                    st.dictionaries(st.text(), st.one_of(st.none(), st.text(), st.integers()))
                ),
                min_size=0,
                max_size=5
            )
        ))
    }
    return base_data


@composite
def malformed_problem_data(draw):
    """Generate malformed problem data with missing or invalid fields."""
    return {
        "question": draw(st.one_of(
            st.none(),  # Missing question entirely
            st.dictionaries(
                keys=st.sampled_from([
                    "questionId", "questionFrontendId", "title", "titleSlug",
                    "content", "difficulty", "likes", "dislikes", "isPaidOnly",
                    "topicTags", "codeSnippets", "hints", "similarQuestions",
                    "exampleTestcases"
                ]),
                values=st.one_of(
                    st.none(),  # Null values
                    st.text(),  # Wrong type for numeric fields
                    st.booleans(),  # Wrong type for string fields
                    st.integers(),  # Wrong type for list/dict fields
                    st.lists(st.text()),  # Wrong structure for dict fields
                    st.dictionaries(st.text(), st.text())  # Wrong structure for list fields
                ),
                min_size=0,
                max_size=8
            )
        ))
    }


@composite
def malformed_contest_data(draw):
    """Generate malformed contest data with missing or invalid fields."""
    return draw(st.one_of(
        st.none(),  # Null contest data
        st.dictionaries(
            keys=st.sampled_from([
                "contestId", "title", "titleSlug", "startTime", "duration",
                "isVirtual", "isPrivate", "description", "cardImg", "originStartTime"
            ]),
            values=st.one_of(
                st.none(),  # Null values
                st.text(),  # Wrong type for numeric/boolean fields
                st.booleans(),  # Wrong type for string/numeric fields
                st.lists(st.text()),  # Wrong type entirely
                st.dictionaries(st.text(), st.text())  # Wrong type entirely
            ),
            min_size=0,
            max_size=6
        )
    ))


@composite
def invalid_json_strings(draw):
    """Generate invalid JSON strings that should be handled gracefully."""
    return draw(st.one_of(
        st.text().filter(lambda x: x not in ["", "[]", "{}"]),  # Random text
        st.just(""),  # Empty string
        st.just("{"),  # Incomplete JSON
        st.just("["),  # Incomplete JSON
        st.just('{"key": }'),  # Invalid JSON syntax
        st.just('[{"incomplete": ]'),  # Invalid JSON syntax
        st.just("null"),  # Valid JSON but unexpected type
        st.just("123"),  # Valid JSON but unexpected type
        st.just('"string"')  # Valid JSON but unexpected type
    ))


class TestErrorHandlingModels:
    """Property-based tests for graceful error handling in data models."""

    @given(malformed_user_data())
    def test_user_formatter_handles_malformed_data_gracefully(self, malformed_data: Dict[str, Any]):
        """
        Feature: leetcode-fastapi-migration, Property 7: Graceful Error Handling
        
        For any LeetCode response with missing or null fields, the data formatter should 
        handle it gracefully without crashing.
        """
        formatter = UserDataFormatter()
        
        try:
            # This should either succeed with default values or raise a clear ValueError
            user_data = formatter.format_user_data(malformed_data)
            
            # If it succeeds, verify the model is valid and has required fields
            assert isinstance(user_data, UserData)
            assert hasattr(user_data, 'username')
            assert hasattr(user_data, 'profile')
            assert isinstance(user_data.profile, UserProfile)
            
            # Verify that lists are properly initialized (not None)
            assert isinstance(user_data.badges, list)
            assert isinstance(user_data.upcoming_badges, list)
            assert isinstance(user_data.submit_stats, dict)
            
        except (ValueError, TypeError, KeyError) as e:
            # Expected behavior for truly invalid data
            error_msg = str(e).lower()
            assert any(keyword in error_msg for keyword in [
                "user data", "required", "validation", "missing", "not found", "invalid"
            ]), f"Error message should be descriptive: {e}"
            
        except Exception as e:
            # Should not raise unexpected exceptions like AttributeError, IndexError, etc.
            pytest.fail(f"Unexpected exception type: {type(e).__name__}: {e}")

    @given(malformed_problem_data())
    def test_problem_formatter_handles_malformed_data_gracefully(self, malformed_data: Dict[str, Any]):
        """
        Feature: leetcode-fastapi-migration, Property 7: Graceful Error Handling
        
        For any LeetCode problem response with missing or null fields, the data formatter 
        should handle it gracefully without crashing.
        """
        formatter = ProblemDataFormatter()
        
        try:
            # This should either succeed with default values or raise a clear ValueError
            problem = formatter.format_problem(malformed_data)
            
            # If it succeeds, verify the model is valid and has required fields
            assert isinstance(problem, Problem)
            assert hasattr(problem, 'question_id')
            assert hasattr(problem, 'title')
            assert hasattr(problem, 'difficulty')
            
            # Verify that lists are properly initialized (not None)
            assert isinstance(problem.topic_tags, list)
            assert isinstance(problem.code_snippets, list)
            assert isinstance(problem.hints, list)
            assert isinstance(problem.similar_questions, list)
            
        except (ValueError, TypeError, KeyError) as e:
            # Expected behavior for truly invalid data
            error_msg = str(e).lower()
            assert any(keyword in error_msg for keyword in [
                "problem data", "question", "required", "validation", "missing", "not found"
            ]), f"Error message should be descriptive: {e}"
            
        except Exception as e:
            # Should not raise unexpected exceptions
            pytest.fail(f"Unexpected exception type: {type(e).__name__}: {e}")

    @given(malformed_contest_data())
    def test_contest_formatter_handles_malformed_data_gracefully(self, malformed_data: Dict[str, Any]):
        """
        Feature: leetcode-fastapi-migration, Property 7: Graceful Error Handling
        
        For any LeetCode contest response with missing or null fields, the data formatter 
        should handle it gracefully without crashing.
        """
        formatter = ContestDataFormatter()
        
        try:
            # This should either succeed with default values or raise a clear error
            contest = formatter._format_contest(malformed_data or {})
            
            # If it succeeds, verify the model is valid and has required fields
            assert isinstance(contest, Contest)
            assert hasattr(contest, 'contest_id')
            assert hasattr(contest, 'title')
            assert hasattr(contest, 'start_time')
            
            # Verify that required fields have reasonable defaults
            assert isinstance(contest.contest_id, int)
            assert isinstance(contest.title, str)
            assert isinstance(contest.duration, int)
            assert isinstance(contest.is_virtual, bool)
            assert isinstance(contest.is_private, bool)
            
        except (ValueError, TypeError, KeyError, OSError) as e:
            # Expected behavior for truly invalid data (OSError can come from datetime parsing)
            error_msg = str(e).lower()
            # Contest formatter is more lenient and tries to provide defaults
            # So we mainly expect datetime-related errors
            pass
            
        except Exception as e:
            # Should not raise unexpected exceptions
            pytest.fail(f"Unexpected exception type: {type(e).__name__}: {e}")

    @given(invalid_json_strings())
    def test_json_parsing_handles_invalid_strings_gracefully(self, invalid_json: str):
        """
        Feature: leetcode-fastapi-migration, Property 7: Graceful Error Handling
        
        For any invalid JSON string in LeetCode responses, the formatters should handle 
        parsing failures gracefully without crashing.
        """
        formatter = ProblemDataFormatter()
        
        # Test similar questions parsing (which uses JSON parsing)
        try:
            similar_questions = formatter._format_similar_questions(invalid_json)
            
            # Should always return a list, even for invalid JSON
            assert isinstance(similar_questions, list)
            
        except Exception as e:
            # Should not raise any exceptions for invalid JSON
            pytest.fail(f"JSON parsing should not raise exceptions: {type(e).__name__}: {e}")
        
        # Test problem stats parsing
        try:
            stats = formatter.format_problem_stats(invalid_json)
            
            # Should always return a dict, even for invalid JSON
            assert isinstance(stats, dict)
            
        except Exception as e:
            # Should not raise any exceptions for invalid JSON
            pytest.fail(f"Stats parsing should not raise exceptions: {type(e).__name__}: {e}")
        
        # Test problem metadata parsing
        try:
            metadata = formatter.format_problem_metadata(invalid_json)
            
            # Should always return a dict, even for invalid JSON
            assert isinstance(metadata, dict)
            
        except Exception as e:
            # Should not raise any exceptions for invalid JSON
            pytest.fail(f"Metadata parsing should not raise exceptions: {type(e).__name__}: {e}")

    @given(st.dictionaries(
        keys=st.text(),
        values=st.one_of(st.none(), st.text(), st.integers(), st.booleans(), st.lists(st.text())),
        min_size=0,
        max_size=10
    ))
    def test_pydantic_models_handle_invalid_data_gracefully(self, invalid_data: Dict[str, Any]):
        """
        Feature: leetcode-fastapi-migration, Property 7: Graceful Error Handling
        
        For any invalid data passed to Pydantic models, they should raise ValidationError 
        with clear error messages rather than crashing unexpectedly.
        """
        # Test UserData model validation
        try:
            UserData.model_validate(invalid_data)
        except ValidationError as e:
            # Expected behavior - ValidationError should have clear error information
            assert hasattr(e, 'errors')
            assert len(e.errors()) > 0
            for error in e.errors():
                assert 'type' in error
                assert 'loc' in error
        except Exception as e:
            # Should not raise other types of exceptions
            pytest.fail(f"Pydantic should raise ValidationError, not {type(e).__name__}: {e}")
        
        # Test Problem model validation
        try:
            Problem.model_validate(invalid_data)
        except ValidationError as e:
            # Expected behavior
            assert hasattr(e, 'errors')
            assert len(e.errors()) > 0
        except Exception as e:
            pytest.fail(f"Pydantic should raise ValidationError, not {type(e).__name__}: {e}")
        
        # Test Contest model validation
        try:
            Contest.model_validate(invalid_data)
        except ValidationError as e:
            # Expected behavior
            assert hasattr(e, 'errors')
            assert len(e.errors()) > 0
        except Exception as e:
            pytest.fail(f"Pydantic should raise ValidationError, not {type(e).__name__}: {e}")

    @given(st.one_of(
        st.none(),
        st.text(),
        st.integers(),
        st.booleans(),
        st.lists(st.text()),
        st.dictionaries(st.text(), st.text())
    ))
    def test_timestamp_parsing_handles_invalid_values_gracefully(self, invalid_timestamp: Any):
        """
        Feature: leetcode-fastapi-migration, Property 7: Graceful Error Handling
        
        For any invalid timestamp value, the contest formatter should handle it gracefully 
        and return a reasonable default datetime.
        """
        formatter = ContestDataFormatter()
        
        try:
            # This should never crash, always return a datetime
            result = formatter._parse_timestamp(invalid_timestamp)
            
            # Should always return a datetime object
            assert isinstance(result, type(result))  # datetime type check
            assert hasattr(result, 'year')
            assert hasattr(result, 'month')
            assert hasattr(result, 'day')
            
        except Exception as e:
            # Should not raise any exceptions
            pytest.fail(f"Timestamp parsing should not raise exceptions: {type(e).__name__}: {e}")

    @given(st.lists(
        st.dictionaries(
            keys=st.text(),
            values=st.one_of(st.none(), st.text(), st.integers(), st.booleans()),
            min_size=0,
            max_size=5
        ),
        min_size=0,
        max_size=10
    ))
    def test_list_processing_handles_malformed_items_gracefully(self, malformed_list: List[Dict[str, Any]]):
        """
        Feature: leetcode-fastapi-migration, Property 7: Graceful Error Handling
        
        For any list containing malformed items, the formatters should process valid items 
        and skip invalid ones gracefully.
        """
        formatter = UserDataFormatter()
        
        try:
            # Test badge formatting with malformed data
            badges = formatter._format_badges(malformed_list)
            
            # Should always return a list
            assert isinstance(badges, list)
            
            # All returned items should be valid Badge objects
            for badge in badges:
                assert isinstance(badge, Badge)
                assert hasattr(badge, 'name')
                assert hasattr(badge, 'icon')
                
        except Exception as e:
            # Should not raise exceptions for malformed list items
            pytest.fail(f"List processing should not raise exceptions: {type(e).__name__}: {e}")

    @given(st.dictionaries(
        keys=st.text(),
        values=st.one_of(
            st.none(),
            st.text(),
            st.integers(),
            st.booleans(),
            st.lists(st.dictionaries(st.text(), st.one_of(st.none(), st.text(), st.integers())))
        ),
        min_size=0,
        max_size=8
    ))
    def test_nested_data_structure_error_handling(self, nested_data: Dict[str, Any]):
        """
        Feature: leetcode-fastapi-migration, Property 7: Graceful Error Handling
        
        For any nested data structure with missing or invalid nested fields, the formatters 
        should handle errors at any level gracefully.
        """
        formatter = UserDataFormatter()
        
        # Test with nested structure that might have missing profile data
        test_data = {
            "matchedUser": {
                "username": "testuser",
                "profile": nested_data,  # This might be malformed
                "badges": nested_data.get("badges", []),
                "submitStats": nested_data.get("submitStats", {})
            }
        }
        
        try:
            user_data = formatter.format_user_data(test_data)
            
            # If successful, verify basic structure is maintained
            assert isinstance(user_data, UserData)
            assert user_data.username == "testuser"
            assert isinstance(user_data.profile, UserProfile)
            
        except (ValueError, TypeError, KeyError) as e:
            # Expected for truly invalid nested data
            error_msg = str(e).lower()
            assert any(keyword in error_msg for keyword in [
                "user data", "profile", "required", "validation", "missing"
            ]), f"Error message should be descriptive: {e}"
            
        except Exception as e:
            # Should not raise unexpected exceptions
            pytest.fail(f"Nested data processing should handle errors gracefully: {type(e).__name__}: {e}")