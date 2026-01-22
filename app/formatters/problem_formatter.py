"""
Problem data formatter for transforming raw LeetCode API responses into structured Problem models.
"""

from typing import Dict, Any, List, Optional
from app.models.problem import Problem, DailyProblem, TopicTag, CodeSnippet


class ProblemDataFormatter:
    """Formatter for problem-related data from LeetCode GraphQL API."""

    def format_daily_problem(self, raw_data: Dict[str, Any]) -> DailyProblem:
        """
        Transform raw LeetCode daily problem data into DailyProblem model.
        
        Args:
            raw_data: Raw response from LeetCode GraphQL API
            
        Returns:
            DailyProblem: Formatted daily problem model
            
        Raises:
            ValueError: If required daily problem data is missing
        """
        daily_challenge = raw_data.get("activeDailyCodingChallengeQuestion")
        if not daily_challenge:
            raise ValueError("No daily problem data found in response")

        date = daily_challenge.get("date", "")
        link = daily_challenge.get("link", "")
        
        question_data = daily_challenge.get("question", {})
        question = self._format_problem(question_data)

        return DailyProblem(
            date=date,
            link=link,
            question=question
        )

    def format_problem(self, raw_data: Dict[str, Any]) -> Problem:
        """
        Transform raw LeetCode problem data into Problem model.
        
        Args:
            raw_data: Raw response from LeetCode GraphQL API
            
        Returns:
            Problem: Formatted problem model
            
        Raises:
            ValueError: If required problem data is missing
        """
        question_data = raw_data.get("question")
        if not question_data:
            raise ValueError("No problem data found in response")

        return self._format_problem(question_data)

    def _format_problem(self, question_data: Dict[str, Any]) -> Problem:
        """Format a single problem from question data."""
        # Handle None or non-dict question data
        if not isinstance(question_data, dict):
            raise ValueError("Invalid question data: expected dictionary")
            
        # Safely extract and convert numeric fields
        def safe_int_convert(value, default=0):
            if isinstance(value, (int, float)):
                return int(value)
            if isinstance(value, str):
                if value == "":
                    return default
                try:
                    return int(value)
                except ValueError:
                    return default
            return default
            
        def safe_bool_convert(value, default=False):
            if isinstance(value, bool):
                return value
            if isinstance(value, str):
                return value.lower() in ('true', '1', 'yes')
            if isinstance(value, (int, float)):
                return bool(value)
            return default
        
        # Extract basic problem information with safe conversions
        question_id = safe_int_convert(question_data.get("questionId"))
        question_frontend_id = safe_int_convert(question_data.get("questionFrontendId"))
        title = str(question_data.get("title", ""))
        title_slug = str(question_data.get("titleSlug", ""))
        content = str(question_data.get("content", ""))
        difficulty = str(question_data.get("difficulty", ""))
        likes = safe_int_convert(question_data.get("likes"))
        dislikes = safe_int_convert(question_data.get("dislikes"))
        is_paid_only = safe_bool_convert(question_data.get("isPaidOnly"))

        # Format topic tags
        topic_tags = self._format_topic_tags(question_data.get("topicTags", []))

        # Format code snippets
        code_snippets = self._format_code_snippets(question_data.get("codeSnippets", []))

        # Extract hints - ensure it's a list
        hints = question_data.get("hints", [])
        if not isinstance(hints, list):
            hints = []

        # Format similar questions
        similar_questions = self._format_similar_questions(question_data.get("similarQuestions", ""))

        # Extract example test cases
        example_testcases = question_data.get("exampleTestcases")

        return Problem(
            question_id=question_id,
            question_frontend_id=question_frontend_id,
            title=title,
            title_slug=title_slug,
            content=content,
            difficulty=difficulty,
            likes=likes,
            dislikes=dislikes,
            is_paid_only=is_paid_only,
            topic_tags=topic_tags,
            code_snippets=code_snippets,
            hints=hints,
            similar_questions=similar_questions,
            example_testcases=example_testcases
        )

    def _format_topic_tags(self, tags_data: List[Dict[str, Any]]) -> List[TopicTag]:
        """Format topic tags."""
        # Handle None or non-list tags data
        if not isinstance(tags_data, list):
            return []
            
        topic_tags = []
        for tag_data in tags_data:
            # Skip non-dict items
            if not isinstance(tag_data, dict):
                continue
                
            topic_tag = TopicTag(
                name=str(tag_data.get("name", "")),
                slug=str(tag_data.get("slug", "")),
                translated_name=tag_data.get("translatedName")
            )
            topic_tags.append(topic_tag)
        return topic_tags

    def _format_code_snippets(self, snippets_data: List[Dict[str, Any]]) -> List[CodeSnippet]:
        """Format code snippets."""
        # Handle None or non-list snippets data
        if not isinstance(snippets_data, list):
            return []
            
        code_snippets = []
        for snippet_data in snippets_data:
            # Skip non-dict items
            if not isinstance(snippet_data, dict):
                continue
                
            code_snippet = CodeSnippet(
                lang=str(snippet_data.get("lang", "")),
                lang_slug=str(snippet_data.get("langSlug", "")),
                code=str(snippet_data.get("code", ""))
            )
            code_snippets.append(code_snippet)
        return code_snippets

    def _format_similar_questions(self, similar_questions_str: str) -> List[Dict[str, Any]]:
        """
        Format similar questions from JSON string.
        
        Args:
            similar_questions_str: JSON string containing similar questions
            
        Returns:
            List of similar question dictionaries
        """
        import json
        
        # Handle None or non-string input
        if not isinstance(similar_questions_str, str) or not similar_questions_str.strip():
            return []
            
        try:
            similar_questions = json.loads(similar_questions_str)
            if isinstance(similar_questions, list):
                return similar_questions
        except (json.JSONDecodeError, TypeError):
            # If parsing fails, return empty list
            pass
            
        return []

    def format_problem_list(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format problem list data from LeetCode API.
        
        Args:
            raw_data: Raw response from LeetCode GraphQL API
            
        Returns:
            Formatted problem list data
        """
        problem_set = raw_data.get("problemsetQuestionList", {})
        total = problem_set.get("total", 0)
        questions_data = problem_set.get("questions", [])

        formatted_questions = []
        for question_data in questions_data:
            formatted_question = {
                "acRate": question_data.get("acRate"),
                "difficulty": question_data.get("difficulty", ""),
                "freqBar": question_data.get("freqBar"),
                "questionFrontendId": question_data.get("questionFrontendId", ""),
                "isFavor": question_data.get("isFavor", False),
                "isPaidOnly": question_data.get("isPaidOnly", False),
                "status": question_data.get("status"),
                "title": question_data.get("title", ""),
                "titleSlug": question_data.get("titleSlug", ""),
                "topicTags": self._format_topic_tags(question_data.get("topicTags", [])),
                "hasSolution": question_data.get("hasSolution", False),
                "hasVideoSolution": question_data.get("hasVideoSolution", False)
            }
            formatted_questions.append(formatted_question)

        return {
            "total": total,
            "questions": formatted_questions
        }

    def format_official_solution(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format official solution data from LeetCode API.
        
        Args:
            raw_data: Raw response from LeetCode GraphQL API
            
        Returns:
            Formatted official solution data
        """
        question_data = raw_data.get("question", {})
        solution_data = question_data.get("solution", {})

        if not solution_data:
            return {"solution": None}

        formatted_solution = {
            "id": solution_data.get("id"),
            "title": solution_data.get("title", ""),
            "content": solution_data.get("content", ""),
            "contentTypeId": solution_data.get("contentTypeId"),
            "paidOnly": solution_data.get("paidOnly", False),
            "hasVideoSolution": solution_data.get("hasVideoSolution", False),
            "paidOnlyVideo": solution_data.get("paidOnlyVideo", False),
            "canSeeDetail": solution_data.get("canSeeDetail", False)
        }

        # Format rating information if available
        rating_data = solution_data.get("rating", {})
        if rating_data:
            formatted_solution["rating"] = {
                "count": rating_data.get("count", 0),
                "average": rating_data.get("average", 0),
                "userRating": rating_data.get("userRating")
            }

        # Format topic information if available
        topic_data = solution_data.get("topic", {})
        if topic_data:
            formatted_solution["topic"] = {
                "id": topic_data.get("id"),
                "commentCount": topic_data.get("commentCount", 0),
                "topLevelCommentCount": topic_data.get("topLevelCommentCount", 0),
                "viewCount": topic_data.get("viewCount", 0),
                "subscribed": topic_data.get("subscribed", False),
                "solutionTags": topic_data.get("solutionTags", []),
                "post": topic_data.get("post", {})
            }

        return {"solution": formatted_solution}

    def format_problem_stats(self, stats_str: str) -> Dict[str, Any]:
        """
        Format problem statistics from JSON string.
        
        Args:
            stats_str: JSON string containing problem statistics
            
        Returns:
            Formatted statistics dictionary
        """
        import json
        
        # Handle None or non-string input
        if not isinstance(stats_str, str) or not stats_str.strip():
            return {}
            
        try:
            stats = json.loads(stats_str)
            if isinstance(stats, dict):
                return stats
        except (json.JSONDecodeError, TypeError):
            # If parsing fails, return empty dict
            pass
            
        return {}

    def format_problem_metadata(self, metadata_str: str) -> Dict[str, Any]:
        """
        Format problem metadata from JSON string.
        
        Args:
            metadata_str: JSON string containing problem metadata
            
        Returns:
            Formatted metadata dictionary
        """
        import json
        
        # Handle None or non-string input
        if not isinstance(metadata_str, str) or not metadata_str.strip():
            return {}
            
        try:
            metadata = json.loads(metadata_str)
            if isinstance(metadata, dict):
                return metadata
        except (json.JSONDecodeError, TypeError):
            # If parsing fails, return empty dict
            pass
            
        return {}