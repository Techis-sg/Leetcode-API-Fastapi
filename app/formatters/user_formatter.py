"""
User data formatter for transforming raw LeetCode API responses into structured UserData models.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from app.models.user import UserData, UserProfile, Badge, SubmissionStats


class UserDataFormatter:
    """Formatter for user-related data from LeetCode GraphQL API."""

    def format_user_data(self, raw_data: Dict[str, Any]) -> UserData:
        """
        Transform raw LeetCode user data into UserData model.
        
        Args:
            raw_data: Raw response from LeetCode GraphQL API
            
        Returns:
            UserData: Formatted user data model
            
        Raises:
            ValueError: If required user data is missing
        """
        matched_user = raw_data.get("matchedUser")
        if not matched_user:
            raise ValueError("No user data found in response")

        # Extract basic user information
        username = matched_user.get("username", "")
        github_url = matched_user.get("githubUrl")
        twitter_url = matched_user.get("twitterUrl")
        linkedin_url = matched_user.get("linkedinUrl")

        # Format profile data
        profile = self._format_user_profile(matched_user.get("profile", {}))

        # Format badges
        badges = self._format_badges(matched_user.get("badges", []))
        active_badge = self._format_badge(matched_user.get("activeBadge")) if matched_user.get("activeBadge") else None
        upcoming_badges = self._format_badges(matched_user.get("upcomingBadges", []))

        # Format submission statistics
        submit_stats = self._format_submit_stats(matched_user.get("submitStats", {}))

        # Get submission calendar
        submission_calendar = matched_user.get("submissionCalendar")

        return UserData(
            username=username,
            github_url=github_url,
            twitter_url=twitter_url,
            linkedin_url=linkedin_url,
            profile=profile,
            badges=badges,
            active_badge=active_badge,
            upcoming_badges=upcoming_badges,
            submit_stats=submit_stats,
            submission_calendar=submission_calendar
        )

    def _format_user_profile(self, profile_data: Dict[str, Any]) -> UserProfile:
        """Format user profile information."""
        # Handle None or non-dict profile data
        if not isinstance(profile_data, dict):
            profile_data = {}
            
        # Safely extract values with type checking
        websites = profile_data.get("websites", [])
        if not isinstance(websites, list):
            websites = []
            
        skill_tags = profile_data.get("skillTags", [])
        if not isinstance(skill_tags, list):
            skill_tags = []
            
        # Safely convert numeric fields
        ranking = profile_data.get("ranking", 0)
        if not isinstance(ranking, (int, float)):
            ranking = 0
            
        reputation = profile_data.get("reputation", 0)
        if not isinstance(reputation, (int, float)):
            reputation = 0
            
        return UserProfile(
            real_name=profile_data.get("realName"),
            user_avatar=profile_data.get("userAvatar", ""),
            birthday=profile_data.get("birthday"),
            ranking=int(ranking),
            reputation=int(reputation),
            websites=websites,
            country_name=profile_data.get("countryName"),
            company=profile_data.get("company"),
            school=profile_data.get("school"),
            skill_tags=skill_tags,
            about_me=profile_data.get("aboutMe")
        )

    def _format_badges(self, badges_data: List[Dict[str, Any]]) -> List[Badge]:
        """Format list of badges."""
        # Handle None or non-list badges data
        if not isinstance(badges_data, list):
            return []
            
        badges = []
        for badge_data in badges_data:
            # Skip non-dict items
            if not isinstance(badge_data, dict):
                continue
                
            badge = self._format_badge(badge_data)
            if badge:
                badges.append(badge)
        return badges

    def _format_badge(self, badge_data: Optional[Dict[str, Any]]) -> Optional[Badge]:
        """Format a single badge."""
        if not isinstance(badge_data, dict):
            return None

        # Handle different badge data structures
        name = badge_data.get("name") or badge_data.get("displayName", "")
        icon = badge_data.get("icon", "")
        display_name = badge_data.get("displayName")
        
        # Parse creation date if available
        creation_date = None
        if badge_data.get("creationDate"):
            try:
                # LeetCode returns timestamps in seconds
                timestamp = badge_data["creationDate"]
                if isinstance(timestamp, (int, float)):
                    creation_date = datetime.fromtimestamp(timestamp)
                elif isinstance(timestamp, str) and timestamp.isdigit():
                    creation_date = datetime.fromtimestamp(int(timestamp))
            except (ValueError, TypeError, OSError):
                # If parsing fails, leave as None
                pass

        return Badge(
            name=name,
            icon=icon,
            display_name=display_name,
            creation_date=creation_date
        )

    def _format_submit_stats(self, stats_data: Dict[str, Any]) -> Dict[str, List[SubmissionStats]]:
        """Format submission statistics."""
        # Handle None or non-dict stats data
        if not isinstance(stats_data, dict):
            return {}
            
        formatted_stats = {}

        # Handle both total and accepted submissions
        for stat_type in ["totalSubmissionNum", "acSubmissionNum"]:
            if stat_type in stats_data and isinstance(stats_data[stat_type], list):
                formatted_stats[stat_type] = []
                for stat in stats_data[stat_type]:
                    # Skip non-dict items
                    if not isinstance(stat, dict):
                        continue
                        
                    # Safely extract and convert values
                    difficulty = stat.get("difficulty", "")
                    if not isinstance(difficulty, str):
                        difficulty = str(difficulty) if difficulty is not None else ""
                        
                    count = stat.get("count", 0)
                    if not isinstance(count, (int, float)):
                        try:
                            count = int(count) if count is not None else 0
                        except (ValueError, TypeError):
                            count = 0
                            
                    submissions = stat.get("submissions", 0)
                    if not isinstance(submissions, (int, float)):
                        try:
                            submissions = int(submissions) if submissions is not None else 0
                        except (ValueError, TypeError):
                            submissions = 0
                    
                    submission_stat = SubmissionStats(
                        difficulty=difficulty,
                        count=count,
                        submissions=submissions
                    )
                    formatted_stats[stat_type].append(submission_stat)

        return formatted_stats

    def format_recent_submissions(self, submissions_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Format recent submissions data.
        
        Args:
            submissions_data: List of recent submission data
            
        Returns:
            List of formatted submission dictionaries
        """
        formatted_submissions = []
        
        for submission in submissions_data:
            formatted_submission = {
                "title": submission.get("title", ""),
                "titleSlug": submission.get("titleSlug", ""),
                "timestamp": submission.get("timestamp", ""),
                "statusDisplay": submission.get("statusDisplay", ""),
                "lang": submission.get("lang", "")
            }
            formatted_submissions.append(formatted_submission)
            
        return formatted_submissions

    def format_language_stats(self, language_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format language statistics data.
        
        Args:
            language_data: Raw language statistics from LeetCode API
            
        Returns:
            Formatted language statistics
        """
        matched_user = language_data.get("matchedUser", {})
        language_counts = matched_user.get("languageProblemCount", [])
        
        formatted_languages = []
        for lang_stat in language_counts:
            formatted_languages.append({
                "languageName": lang_stat.get("languageName", ""),
                "problemsSolved": lang_stat.get("problemsSolved", 0)
            })
            
        return {"languageProblemCount": formatted_languages}

    def format_skill_stats(self, skill_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format skill statistics data.
        
        Args:
            skill_data: Raw skill statistics from LeetCode API
            
        Returns:
            Formatted skill statistics
        """
        matched_user = skill_data.get("matchedUser", {})
        tag_counts = matched_user.get("tagProblemCounts", {})
        
        formatted_skills = {}
        for level in ["fundamental", "intermediate", "advanced"]:
            if level in tag_counts:
                formatted_skills[level] = []
                for skill in tag_counts[level]:
                    formatted_skills[level].append({
                        "tagName": skill.get("tagName", ""),
                        "tagSlug": skill.get("tagSlug", ""),
                        "problemsSolved": skill.get("problemsSolved", 0)
                    })
                    
        return {"tagProblemCounts": formatted_skills}

    def format_contest_ranking(self, contest_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format user contest ranking data.
        
        Args:
            contest_data: Raw contest ranking data from LeetCode API
            
        Returns:
            Formatted contest ranking data
        """
        ranking_info = contest_data.get("userContestRanking", {})
        ranking_history = contest_data.get("userContestRankingHistory", [])
        
        formatted_ranking = {
            "attendedContestsCount": ranking_info.get("attendedContestsCount", 0),
            "rating": ranking_info.get("rating"),
            "globalRanking": ranking_info.get("globalRanking"),
            "totalParticipants": ranking_info.get("totalParticipants"),
            "topPercentage": ranking_info.get("topPercentage"),
            "badge": ranking_info.get("badge")
        }
        
        formatted_history = []
        for history_item in ranking_history:
            formatted_history.append({
                "attended": history_item.get("attended", False),
                "rating": history_item.get("rating"),
                "ranking": history_item.get("ranking"),
                "trendDirection": history_item.get("trendDirection"),
                "problemsSolved": history_item.get("problemsSolved", 0),
                "totalProblems": history_item.get("totalProblems", 0),
                "finishTimeInSeconds": history_item.get("finishTimeInSeconds"),
                "contest": history_item.get("contest", {})
            })
            
        return {
            "userContestRanking": formatted_ranking,
            "userContestRankingHistory": formatted_history
        }