"""
GraphQL type converters for converting between Pydantic models and Strawberry types.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime

from app.models.user import UserData, UserProfile as UserProfileModel, Badge as BadgeModel, SubmissionStats as SubmissionStatsModel
from app.models.problem import Problem as ProblemModel, DailyProblem as DailyProblemModel, TopicTag as TopicTagModel, CodeSnippet as CodeSnippetModel
from app.models.contest import Contest as ContestModel, ContestRanking as ContestRankingModel, ContestHistory as ContestHistoryModel

from app.graphql.schema import (
    User, UserProfile, Badge, SubmissionStats,
    Problem, DailyProblem, TopicTag, CodeSnippet,
    Contest, ContestRanking, ContestHistory,
    Submission, LanguageStats, SkillStats, OfficialSolution,
    ProblemList, CalendarData
)


class GraphQLTypeConverter:
    """Converter class for transforming Pydantic models to Strawberry GraphQL types."""

    @staticmethod
    def badge_to_graphql(badge: BadgeModel) -> Badge:
        """Convert Pydantic Badge model to GraphQL Badge type."""
        return Badge(
            name=badge.name,
            icon=badge.icon,
            display_name=badge.display_name,
            creation_date=badge.creation_date
        )

    @staticmethod
    def user_profile_to_graphql(profile: UserProfileModel) -> UserProfile:
        """Convert Pydantic UserProfile model to GraphQL UserProfile type."""
        return UserProfile(
            real_name=profile.real_name,
            user_avatar=profile.user_avatar,
            birthday=profile.birthday,
            ranking=profile.ranking,
            reputation=profile.reputation,
            websites=profile.websites,
            country_name=profile.country_name,
            company=profile.company,
            school=profile.school,
            skill_tags=profile.skill_tags,
            about_me=profile.about_me
        )

    @staticmethod
    def submission_stats_to_graphql(stats: SubmissionStatsModel) -> SubmissionStats:
        """Convert Pydantic SubmissionStats model to GraphQL SubmissionStats type."""
        return SubmissionStats(
            difficulty=stats.difficulty,
            count=stats.count,
            submissions=stats.submissions
        )

    @staticmethod
    def user_to_graphql(user: UserData) -> User:
        """Convert Pydantic UserData model to GraphQL User type."""
        return User(
            username=user.username,
            github_url=user.github_url,
            twitter_url=user.twitter_url,
            linkedin_url=user.linkedin_url,
            profile=GraphQLTypeConverter.user_profile_to_graphql(user.profile),
            badges=[GraphQLTypeConverter.badge_to_graphql(badge) for badge in user.badges],
            active_badge=GraphQLTypeConverter.badge_to_graphql(user.active_badge) if user.active_badge else None,
            upcoming_badges=[GraphQLTypeConverter.badge_to_graphql(badge) for badge in user.upcoming_badges],
            submission_calendar=user.submission_calendar
        )

    @staticmethod
    def topic_tag_to_graphql(tag: TopicTagModel) -> TopicTag:
        """Convert Pydantic TopicTag model to GraphQL TopicTag type."""
        return TopicTag(
            name=tag.name,
            slug=tag.slug,
            translated_name=tag.translated_name
        )

    @staticmethod
    def code_snippet_to_graphql(snippet: CodeSnippetModel) -> CodeSnippet:
        """Convert Pydantic CodeSnippet model to GraphQL CodeSnippet type."""
        return CodeSnippet(
            lang=snippet.lang,
            lang_slug=snippet.lang_slug,
            code=snippet.code
        )

    @staticmethod
    def problem_to_graphql(problem: ProblemModel) -> Problem:
        """Convert Pydantic Problem model to GraphQL Problem type."""
        return Problem(
            question_id=problem.question_id,
            question_frontend_id=problem.question_frontend_id,
            title=problem.title,
            title_slug=problem.title_slug,
            content=problem.content,
            difficulty=problem.difficulty,
            likes=problem.likes,
            dislikes=problem.dislikes,
            is_paid_only=problem.is_paid_only,
            topic_tags=[GraphQLTypeConverter.topic_tag_to_graphql(tag) for tag in problem.topic_tags],
            code_snippets=[GraphQLTypeConverter.code_snippet_to_graphql(snippet) for snippet in problem.code_snippets],
            hints=problem.hints,
            example_testcases=problem.example_testcases
        )

    @staticmethod
    def daily_problem_to_graphql(daily_problem: DailyProblemModel) -> DailyProblem:
        """Convert Pydantic DailyProblem model to GraphQL DailyProblem type."""
        return DailyProblem(
            date=daily_problem.date,
            link=daily_problem.link,
            question=GraphQLTypeConverter.problem_to_graphql(daily_problem.question)
        )

    @staticmethod
    def contest_to_graphql(contest: ContestModel) -> Contest:
        """Convert Pydantic Contest model to GraphQL Contest type."""
        return Contest(
            contest_id=contest.contest_id,
            title=contest.title,
            title_slug=contest.title_slug,
            start_time=contest.start_time,
            duration=contest.duration,
            is_virtual=contest.is_virtual,
            is_private=contest.is_private,
            description=contest.description,
            card_img=contest.card_img,
            origin_start_time=contest.origin_start_time
        )

    @staticmethod
    def contest_ranking_to_graphql(ranking: ContestRankingModel) -> ContestRanking:
        """Convert Pydantic ContestRanking model to GraphQL ContestRanking type."""
        return ContestRanking(
            user_slug=ranking.user_slug,
            username=ranking.username,
            real_name=ranking.real_name,
            user_avatar=ranking.user_avatar,
            country_code=ranking.country_code,
            country_name=ranking.country_name,
            rank=ranking.rank,
            score=ranking.score,
            finish_time=ranking.finish_time,
            problem_solved_count=ranking.problem_solved_count,
            total_time=ranking.total_time,
            data_region=ranking.data_region
        )

    @staticmethod
    def contest_history_to_graphql(history: ContestHistoryModel) -> ContestHistory:
        """Convert Pydantic ContestHistory model to GraphQL ContestHistory type."""
        return ContestHistory(
            contest=GraphQLTypeConverter.contest_to_graphql(history.contest),
            ranking=GraphQLTypeConverter.contest_ranking_to_graphql(history.ranking) if history.ranking else None,
            problems_solved=history.problems_solved,
            total_problems=history.total_problems,
            rating=history.rating,
            rating_change=history.rating_change,
            attended=history.attended
        )

    @staticmethod
    def submission_dict_to_graphql(submission_data: Dict[str, Any]) -> Submission:
        """Convert submission dictionary to GraphQL Submission type."""
        return Submission(
            title=submission_data.get("title", ""),
            title_slug=submission_data.get("titleSlug", ""),
            timestamp=submission_data.get("timestamp", ""),
            status_display=submission_data.get("statusDisplay", ""),
            lang=submission_data.get("lang", ""),
            runtime=submission_data.get("runtime"),
            memory=submission_data.get("memory"),
            url=submission_data.get("url")
        )

    @staticmethod
    def language_stats_dict_to_graphql(stats_data: Dict[str, Any]) -> LanguageStats:
        """Convert language statistics dictionary to GraphQL LanguageStats type."""
        return LanguageStats(
            language_name=stats_data.get("languageName", ""),
            problem_count=stats_data.get("problemCount", 0)
        )

    @staticmethod
    def skill_stats_dict_to_graphql(stats_data: Dict[str, Any]) -> SkillStats:
        """Convert skill statistics dictionary to GraphQL SkillStats type."""
        return SkillStats(
            tag_name=stats_data.get("tagName", ""),
            tag_slug=stats_data.get("tagSlug", ""),
            problem_solved=stats_data.get("problemsSolved", 0),
            problem_count=stats_data.get("problemCount", 0)
        )

    @staticmethod
    def official_solution_dict_to_graphql(solution_data: Dict[str, Any]) -> OfficialSolution:
        """Convert official solution dictionary to GraphQL OfficialSolution type."""
        solution = solution_data.get("solution", {})
        return OfficialSolution(
            id=solution.get("id", ""),
            title=solution.get("title", ""),
            content=solution.get("content", ""),
            content_type_id=solution.get("contentTypeId", 0),
            can_see_detail=solution.get("canSeeDetail", False),
            rating_count=solution.get("ratingCount", 0),
            rating=solution.get("rating", 0.0)
        )

    @staticmethod
    def problem_list_dict_to_graphql(problems_data: Dict[str, Any]) -> ProblemList:
        """Convert problem list dictionary to GraphQL ProblemList type."""
        questions = problems_data.get("questions", [])
        
        # Convert question dictionaries to Problem objects if needed
        problem_objects = []
        for question in questions:
            if isinstance(question, dict):
                # Create a minimal Problem object from dictionary data
                problem = Problem(
                    question_id=question.get("questionId", 0),
                    question_frontend_id=question.get("questionFrontendId", 0),
                    title=question.get("title", ""),
                    title_slug=question.get("titleSlug", ""),
                    content=question.get("content", ""),
                    difficulty=question.get("difficulty", ""),
                    likes=question.get("likes", 0),
                    dislikes=question.get("dislikes", 0),
                    is_paid_only=question.get("isPaidOnly", False),
                    topic_tags=[],
                    code_snippets=[],
                    hints=[],
                    example_testcases=question.get("exampleTestcases")
                )
                problem_objects.append(problem)
            else:
                # Assume it's already a Problem object
                problem_objects.append(question)
        
        return ProblemList(
            total=problems_data.get("total", len(problem_objects)),
            questions=problem_objects
        )

    @staticmethod
    def calendar_dict_to_graphql(calendar_data: Dict[str, Any]) -> CalendarData:
        """Convert calendar dictionary to GraphQL CalendarData type."""
        return CalendarData(
            active_years=calendar_data.get("activeYears", []),
            streak=calendar_data.get("streak", 0),
            total_active_days=calendar_data.get("totalActiveDays", 0),
            dcc_badges=[],  # Would need to convert badge data if available
            submission_calendar=calendar_data.get("submissionCalendar", "")
        )