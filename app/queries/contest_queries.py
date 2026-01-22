"""
GraphQL queries for contest-related operations.
"""

# All contests query
ALL_CONTESTS_QUERY = """
query allContests {
    allContests {
        title
        titleSlug
        startTime
        duration
        originStartTime
        isVirtual
        containsPremium
    }
}
"""

# User contest ranking and history query
USER_CONTEST_RANKING_QUERY = """
query getUserContestRanking($username: String!) {
    userContestRanking(username: $username) {
        attendedContestsCount
        rating
        globalRanking
        totalParticipants
        topPercentage
        badge {
            name
        }
    }
    userContestRankingHistory(username: $username) {
        attended
        rating
        ranking
        trendDirection
        problemsSolved
        totalProblems
        finishTimeInSeconds
        contest {
            title
            startTime
        }
    }
}
"""