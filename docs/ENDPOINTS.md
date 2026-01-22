# API Endpoints Reference

This document provides a comprehensive table of all available API endpoints in the LeetCode FastAPI.

## Health & Status Endpoints

| Name | Endpoint | Description | Link in API_DOCUMENTATION |
|------|----------|-------------|---------------------------|
| API Root Information | `GET /` | Get basic API information and available endpoints | [API Root](#get-api-information) |
| Health Check | `GET /health` | Detailed health check endpoint for monitoring | [Health Check](#health-check) |
| Cache Statistics | `GET /health/cache` | Get cache performance statistics and metrics | [Cache Stats](#cache-statistics) |
| Rate Limit Statistics | `GET /health/rate-limits` | Get rate limiting statistics and metrics | [Rate Limit Stats](#rate-limit-statistics) |

## User Endpoints

| Name | Endpoint | Description | Link in API_DOCUMENTATION |
|------|----------|-------------|---------------------------|
| Get User Profile | `GET /{username}` | Get comprehensive user profile data | [User Profile](#get-user-profile) |
| Get User Badges | `GET /{username}/badges` | Get user badges information | [User Badges](#get-user-badges) |
| Get User Solved Problems | `GET /{username}/solved` | Get user's solved problems statistics | [User Solved](#get-user-solved-problems) |
| Get User Contest Ranking | `GET /{username}/contest` | Get user's contest ranking information | [User Contest](#get-user-contest-ranking) |
| Get User Contest History | `GET /{username}/contest/history` | Get user's contest history | [Contest History](#get-user-contest-history) |
| Get User Submissions | `GET /{username}/submission` | Get user's recent submissions | [User Submissions](#get-user-submissions) |
| Get User AC Submissions | `GET /{username}/acSubmission` | Get user's recent accepted submissions | [User AC Submissions](#get-user-accepted-submissions) |
| Get User Calendar | `GET /{username}/calendar` | Get user's submission calendar | [User Calendar](#get-user-calendar) |
| Get User Skill Stats | `GET /{username}/skill` | Get user's skill/topic statistics | [User Skill](#get-user-skill-statistics) |
| Get User Profile Simple | `GET /{username}/profile` | Get simplified user profile data | [User Profile Simple](#get-user-profile-simple) |
| Get User Language Stats | `GET /{username}/language` | Get user's programming language statistics | [User Language](#get-user-language-statistics) |
| Get User Progress | `GET /{username}/progress` | Get user's question progress statistics | [User Progress](#get-user-progress) |

### Legacy User Endpoints (Backward Compatibility)

| Name | Endpoint | Description | Link in API_DOCUMENTATION |
|------|----------|-------------|---------------------------|
| User Profile Legacy | `GET /userProfile/{username}` | Legacy endpoint for user profile | [User Profile](#get-user-profile) |
| Skill Stats Legacy | `GET /skillStats/{username}` | Legacy endpoint for skill statistics | [User Skill](#get-user-skill-statistics) |
| Question Progress Legacy | `GET /userProfileUserQuestionProgressV2/{username}` | Legacy endpoint for user question progress | [User Progress](#get-user-progress) |
| Contest Ranking Legacy | `GET /userContestRankingInfo/{username}` | Legacy endpoint for user contest ranking | [User Contest](#get-user-contest-ranking) |

## Problem Endpoints

| Name | Endpoint | Description | Link in API_DOCUMENTATION |
|------|----------|-------------|---------------------------|
| Get Daily Problem | `GET /dailyProblem` | Get the current daily coding challenge problem | [Daily Problem](#get-daily-problem) |
| Get Problem by Slug | `GET /select?titleSlug={titleSlug}` | Get a specific problem by its title slug | [Get Problem](#get-specific-problem) |
| Get Problems List | `GET /problems` | Get a list of problems with optional filtering and pagination | [Problems List](#get-problems-list) |
| Get Problems by Difficulty | `GET /problems/difficulty/{difficulty}` | Get problems filtered by difficulty level | [Problems by Difficulty](#get-problems-by-difficulty) |
| Get Problems by Tags | `GET /problems/tags?tags={tags}` | Get problems filtered by topic tags | [Problems by Tags](#get-problems-by-tags) |
| Search Problems | `GET /problems/search?q={query}` | Search problems by title or content | [Search Problems](#search-problems) |
| Get Random Problem | `GET /problems/random` | Get a random problem with optional filtering | [Random Problem](#get-random-problem) |
| Get Official Solution | `GET /officialSolution?titleSlug={titleSlug}` | Get the official solution for a specific problem | [Official Solution](#get-official-solution) |
| Get Problem Stats | `GET /problems/{titleSlug}/stats` | Get statistics for a specific problem | [Problem Stats](#get-problem-stats) |

### Legacy Problem Endpoints (Backward Compatibility)

| Name | Endpoint | Description | Link in API_DOCUMENTATION |
|------|----------|-------------|---------------------------|
| Select Problem Legacy | `GET /selectProblem?titleSlug={titleSlug}` | Legacy endpoint for selecting a problem | [Get Problem](#get-specific-problem) |
| Problems List Legacy | `GET /problemList` | Legacy endpoint for problems list | [Problems List](#get-problems-list) |
| Daily Problem Legacy | `GET /dailyCodingChallengeV2` | Legacy endpoint for daily problem | [Daily Problem](#get-daily-problem) |

## Contest Endpoints

| Name | Endpoint | Description | Link in API_DOCUMENTATION |
|------|----------|-------------|---------------------------|
| Get All Contests | `GET /contests` | Get all available contests from LeetCode | [All Contests](#get-all-contests) |
| Get Upcoming Contests | `GET /contests/upcoming` | Get upcoming contests that haven't started yet | [Upcoming Contests](#get-upcoming-contests) |
| Get Past Contests | `GET /contests/past` | Get past contests that have already finished | [Past Contests](#get-past-contests) |
| Search Contests | `GET /contests/search?q={query}` | Search contests by title | [Search Contests](#search-contests) |
| Get Contest Statistics | `GET /contests/statistics` | Get general contest statistics | [Contest Statistics](#get-contest-statistics) |
| Get Contests by Year | `GET /contests/year/{year}` | Get contests from a specific year | [Contests by Year](#get-contests-by-year) |
| Get Contest by Slug | `GET /contests/{title_slug}` | Get a specific contest by its title slug | [Contest by Slug](#get-contest-by-slug) |

### Legacy Contest Endpoints (Backward Compatibility)

| Name | Endpoint | Description | Link in API_DOCUMENTATION |
|------|----------|-------------|---------------------------|
| All Contests Legacy | `GET /allContests` | Legacy endpoint for all contests | [All Contests](#get-all-contests) |
| Upcoming Contests Legacy | `GET /upcomingContests` | Legacy endpoint for upcoming contests | [Upcoming Contests](#get-upcoming-contests) |

## GraphQL Endpoint

| Name | Endpoint | Description | Link in API_DOCUMENTATION |
|------|----------|-------------|---------------------------|
| GraphQL API | `POST /graphql` | GraphQL endpoint for flexible data querying | [GraphQL API](#graphql-api) |
| GraphQL Playground | `GET /graphql` | Interactive GraphQL playground interface | [GraphQL Playground](#graphql-playground) |

## Fallback Endpoint

| Name | Endpoint | Description | Link in API_DOCUMENTATION |
|------|----------|-------------|---------------------------|
| Undefined Endpoint Handler | `{METHOD} /{path:path}` | Catch-all route that handles requests to undefined endpoints | [Error Handling](#error-codes) |

## Interactive Documentation Endpoints

| Name | Endpoint | Description | Link in API_DOCUMENTATION |
|------|----------|-------------|---------------------------|
| Swagger UI | `GET /docs` | Interactive API documentation with testing capabilities | [Swagger UI](#swagger-ui) |
| ReDoc | `GET /redoc` | Alternative clean, readable API documentation | [ReDoc](#redoc) |

## Endpoint Summary

- **Total Endpoints**: 40+ endpoints
- **User Endpoints**: 16 (12 main + 4 legacy)
- **Problem Endpoints**: 12 (9 main + 3 legacy)
- **Contest Endpoints**: 9 (7 main + 2 legacy)
- **Health Endpoints**: 4
- **GraphQL Endpoints**: 2
- **Documentation Endpoints**: 2
- **Fallback Endpoints**: 1

## Query Parameters

### Common Parameters

| Parameter | Type | Description | Used In |
|-----------|------|-------------|---------|
| `limit` | integer | Number of items to return (1-100) | Problems, Contests, Submissions |
| `skip` | integer | Number of items to skip for pagination | Problems, Contests |
| `difficulty` | string | Filter by difficulty (Easy, Medium, Hard) | Problems |
| `tags` | string | Comma-separated list of topic tags | Problems |
| `q` | string | Search query string | Search endpoints |
| `year` | integer | Year filter (2000-2100) | Calendar, Contests |

### User-Specific Parameters

| Parameter | Type | Description | Used In |
|-----------|------|-------------|---------|
| `username` | string | LeetCode username (path parameter) | All user endpoints |

### Problem-Specific Parameters

| Parameter | Type | Description | Used In |
|-----------|------|-------------|---------|
| `titleSlug` | string | Problem title slug (e.g., "two-sum") | Problem selection, solutions |
| `categorySlug` | string | Category slug (e.g., "algorithms") | Problem lists |

### Contest-Specific Parameters

| Parameter | Type | Description | Used In |
|-----------|------|-------------|---------|
| `title_slug` | string | Contest title slug | Contest selection |
| `days_back` | integer | Number of days to look back (1-365) | Past contests |

## Response Formats

All REST endpoints return responses in this standardized format:

### Success Response
```json
{
  "success": true,
  "message": "Success message",
  "data": { ... },
  "timestamp": "2024-01-22T10:30:00Z"
}
```

### Error Response
```json
{
  "success": false,
  "message": "Error message",
  "error_code": "ERROR_KEY",
  "details": "Additional error details",
  "timestamp": "2024-01-22T10:30:00Z"
}
```

## Rate Limiting

- **Limit**: 120 requests per hour per IP address
- **Headers**: Rate limit information included in response headers
- **Exceeded**: HTTP 429 returned when limits exceeded

## Authentication

**No authentication required** - All endpoints are publicly accessible.

## CORS Support

All endpoints support Cross-Origin Resource Sharing (CORS) with the following configuration:
- **Origins**: All origins allowed (*)
- **Methods**: GET, POST, PUT, DELETE, OPTIONS
- **Headers**: All headers allowed (*)
- **Credentials**: Supported

---

For detailed information about each endpoint including request/response examples, visit the [Complete API Documentation](API_DOCUMENTATION.md).