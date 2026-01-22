# GraphQL Integration

This directory contains the GraphQL implementation for the LeetCode FastAPI migration using Strawberry GraphQL.

## Files

- `schema.py` - Main GraphQL schema definition with types, input types, enums, and query root
- `resolvers.py` - GraphQL resolver implementations that connect to the service layer
- `types.py` - Type converters for transforming Pydantic models to Strawberry GraphQL types
- `__init__.py` - Module initialization and schema export

## Features

### GraphQL Types

The schema includes comprehensive GraphQL types for:

- **User Types**: User, UserProfile, Badge, SubmissionStats
- **Problem Types**: Problem, DailyProblem, TopicTag, CodeSnippet, ProblemList
- **Contest Types**: Contest, ContestRanking, ContestHistory
- **Submission Types**: Submission, LanguageStats, SkillStats
- **Utility Types**: OfficialSolution, CalendarData

### Input Types

Input types for query parameters:

- `ProblemFilters` - Filter problems by difficulty, tags, keywords, etc.
- `PaginationInput` - Pagination parameters (limit, skip)
- `ContestFilters` - Filter contests by year, type, etc.
- `UserSubmissionFilters` - Filter user submissions

### Enums

GraphQL enums for type safety:

- `DifficultyLevel` - Problem difficulty levels (Easy, Medium, Hard)
- `SubmissionStatus` - Submission status types
- `ProgrammingLanguage` - Programming language options

### Query Fields

The GraphQL API provides the following query fields:

#### User Queries
- `user(username: String!)` - Get user profile
- `userBadges(username: String!)` - Get user badges
- `userSubmissions(username: String!, filters: UserSubmissionFilters)` - Get user submissions
- `userAcSubmissions(username: String!, filters: UserSubmissionFilters)` - Get accepted submissions
- `userLanguageStats(username: String!)` - Get language statistics
- `userSkillStats(username: String!)` - Get skill statistics
- `userContestRanking(username: String!)` - Get contest ranking
- `userContestHistory(username: String!)` - Get contest history
- `userCalendar(username: String!, year: Int!)` - Get submission calendar

#### Problem Queries
- `dailyProblem` - Get today's daily problem
- `problem(titleSlug: String!)` - Get specific problem
- `problems(categorySlug: String, pagination: PaginationInput, filters: ProblemFilters)` - Get problem list
- `problemsByDifficulty(difficulty: DifficultyLevel!, pagination: PaginationInput)` - Filter by difficulty
- `problemsByTags(tags: [String!]!, pagination: PaginationInput)` - Filter by tags
- `searchProblems(query: String!, pagination: PaginationInput)` - Search problems
- `randomProblem(difficulty: DifficultyLevel, tags: [String!])` - Get random problem
- `officialSolution(titleSlug: String!)` - Get official solution

#### Contest Queries
- `contests(filters: ContestFilters)` - Get all contests
- `upcomingContests(limit: Int)` - Get upcoming contests
- `pastContests(limit: Int, daysBack: Int)` - Get past contests
- `contestBySlug(titleSlug: String!)` - Get specific contest
- `searchContests(query: String!, limit: Int)` - Search contests

## Usage

### Accessing GraphQL

The GraphQL endpoint is available at `/graphql` when `ENABLE_GRAPHQL` is set to `true` in settings.

### Example Queries

#### Get User Profile
```graphql
query {
  user(username: "example_user") {
    username
    profile {
      ranking
      reputation
      realName
    }
    badges {
      name
      displayName
      icon
    }
  }
}
```

#### Get Daily Problem
```graphql
query {
  dailyProblem {
    date
    question {
      title
      difficulty
      likes
      dislikes
      topicTags {
        name
        slug
      }
    }
  }
}
```

#### Search Problems
```graphql
query {
  problems(
    pagination: { limit: 10, skip: 0 }
    filters: { difficulty: "Medium", tags: ["array", "string"] }
  ) {
    total
    questions {
      title
      titleSlug
      difficulty
      likes
      dislikes
    }
  }
}
```

### Error Handling

GraphQL resolvers include comprehensive error handling:

- Network errors from LeetCode API are caught and logged
- Invalid parameters return appropriate error messages
- Missing data is handled gracefully with null returns
- All errors are logged for debugging purposes

### Type Conversion

The `types.py` module provides converters between Pydantic models and Strawberry GraphQL types, ensuring:

- Type safety between layers
- Consistent data transformation
- Proper handling of optional fields
- Conversion of complex nested structures

## Integration with FastAPI

The GraphQL schema is integrated with FastAPI through:

1. **Schema Registration**: The schema is registered as a router in `main.py`
2. **Service Layer**: Resolvers use the same service classes as REST endpoints
3. **Error Handling**: Consistent error handling across REST and GraphQL
4. **Middleware**: Shares the same middleware stack as REST endpoints

## Testing

GraphQL integration is tested through:

- Schema validation tests
- Query structure tests
- Error handling tests
- Integration tests with FastAPI

Run GraphQL tests with:
```bash
python -m pytest tests/integration/test_graphql_integration.py -v
```