"""
GraphQL queries for discussion-related operations.
"""

# Discussion topic query with fragments
DISCUSS_TOPIC_QUERY = """
query DiscussTopic($topicId: Int!) {
    topic(id: $topicId) {
        id
        viewCount
        topLevelCommentCount
        subscribed
        title
        pinned
        tags
        hideFromTrending
        post {
            ...DiscussPost
        }
    }
}

fragment DiscussPost on PostNode {
    id
    voteCount
    voteStatus
    content
    updationDate
    creationDate
    status
    isHidden
    coinRewards {
        ...CoinReward
    }
    author {
        isDiscussAdmin
        isDiscussStaff
        username
        nameColor
        activeBadge {
            displayName
            icon
        }
        profile {
            userAvatar
            reputation
        }
        isActive
    }
    authorIsModerator
    isOwnPost
}

fragment CoinReward on ScoreNode {
    id
    score
    description
    date
}
"""

# Discussion comments query with fragments
DISCUSS_COMMENTS_QUERY = """
query discussComments($topicId: Int!, $orderBy: String = "newest_to_oldest", $pageNo: Int = 1, $numPerPage: Int = 10) {
    topicComments(topicId: $topicId, orderBy: $orderBy, pageNo: $pageNo, numPerPage: $numPerPage) {
        data {
            id
            pinned
            pinnedBy {
                username
            }
            post {
                ...DiscussPost
            }
            numChildren
        }
    }
}

fragment DiscussPost on PostNode {
    id
    voteCount
    voteStatus
    content
    updationDate
    creationDate
    status
    isHidden
    coinRewards {
        ...CoinReward
    }
    author {
        isDiscussAdmin
        isDiscussStaff
        username
        nameColor
        activeBadge {
            displayName
            icon
        }
        profile {
            userAvatar
            reputation
        }
        isActive
    }
    authorIsModerator
    isOwnPost
}

fragment CoinReward on ScoreNode {
    id
    score
    description
    date
}
"""

# Trending discussions query
TRENDING_DISCUSS_QUERY = """
query trendingDiscuss($first: Int!) {
    cachedTrendingCategoryTopics(first: $first) {
        id
        title
        post {
            id
            creationDate
            contentPreview
            author {
                username
                isActive
                profile {
                    userAvatar
                }
            }
        }
    }
}
"""