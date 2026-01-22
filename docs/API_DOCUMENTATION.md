# LeetCode FastAPI - Complete API Documentation

## Overview

The LeetCode FastAPI provides comprehensive access to LeetCode user profiles, problems, contests, and statistics through both REST and GraphQL interfaces.

**Base URL**: `https://your-api-domain.com`

## Quick Start

### REST API Example
```bash
# Get user profile
curl https://your-api-domain.com/johndoe

# Get daily problem
curl https://your-api-domain.com/dailyProblem

# Get problems with filtering
curl "https://your-api-domain.com/problems?difficulty=Medium&limit=10"
```

### GraphQL Example
```graphql
query {
  user(username: "johndoe") {
    username
    profile {
      ranking
      reputation
    }
    badges {
      name
      displayName
    }
  }
}
```

## Authentication

**No authentication required** - All endpoints are publicly accessible.

## Rate Limiting

- **Limit**: 120 requests per hour per IP address
- **Headers**: Rate limit information included in response headers
- **Exceeded**: HTTP 429 returned when limits exceeded

## Response Format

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

## REST API Endpoints

### Health & Status

#### Get API Information
```http
GET /
```

**Response Example:**
```json
{
  "success": true,
  "message": "API is running successfully",
  "data": {
    "message": "LeetCode FastAPI is running",
    "version": "2.0.0",
    "title": "LeetCode API",
    "graphql_enabled": true,
    "endpoints": {
      "docs": "/docs",
      "redoc": "/redoc",
      "graphql": "/graphql",
      "health": "/health"
    }
  },
  "timestamp": "2024-01-22T10:30:00Z"
}
```

#### Health Check
```http
GET /health
```

**Response Example:**
```json
{
  "success": true,
  "message": "Service is healthy",
  "data": {
    "status": "healthy",
    "service": "leetcode-fastapi",
    "version": "2.0.0",
    "timestamp": "2024-01-22T10:30:00Z",
    "features": {
      "caching": true,
      "rate_limiting": true,
      "graphql": true
    }
  },
  "timestamp": "2024-01-22T10:30:00Z"
}
```

### User Endpoints

#### Get User Profile
```http
GET /{username}
```

**Parameters:**
- `username` (path, required): LeetCode username

**Response Example:**
```json
{
  "success": true,
  "message": "User profile retrieved successfully for johndoe",
  "data": {
    "username": "johndoe",
    "github_url": "https://github.com/johndoe",
    "twitter_url": "https://twitter.com/johndoe",
    "linkedin_url": "https://linkedin.com/in/johndoe",
    "profile": {
      "real_name": "John Doe",
      "user_avatar": "https://assets.leetcode.com/users/avatars/avatar_1234567890.png",
      "ranking": 12345,
      "reputation": 1500,
      "country_name": "United States",
      "company": "Tech Corp",
      "school": "MIT"
    },
    "badges": [
      {
        "name": "annual-badge-2023",
        "icon": "https://assets.leetcode.com/badges/annual-2023.png",
        "display_name": "Annual Badge 2023"
      }
    ],
    "submit_stats": {
      "acSubmissionNum": [
        {"difficulty": "Easy", "count": 100, "submissions": 120},
        {"difficulty": "Medium", "count": 150, "submissions": 300},
        {"difficulty": "Hard", "count": 50, "submissions": 200}
      ]
    }
  },
  "timestamp": "2024-01-22T10:30:00Z"
}
```

#### Get User Badges
```http
GET /{username}/badges
```

**Parameters:**
- `username` (path, required): LeetCode username

#### Get User Solved Problems
```http
GET /{username}/solved
```

**Parameters:**
- `username` (path, required): LeetCode username

#### Get User Contest Ranking
```http
GET /{username}/contest
```

**Parameters:**
- `username` (path, required): LeetCode username

#### Get User Submissions
```http
GET /{username}/submission
```

**Parameters:**
- `username` (path, required): LeetCode username
- `limit` (query, optional): Number of submissions to return (1-100, default: 20)

#### Get User Accepted Submissions
```http
GET /{username}/acSubmission
```

**Parameters:**
- `username` (path, required): LeetCode username
- `limit` (query, optional): Number of accepted submissions to return (1-100, default: 20)

#### Get User Calendar
```http
GET /{username}/calendar
```

**Parameters:**
- `username` (path, required): LeetCode username
- `year` (query, optional): Year for calendar data (2000-2100, default: current year)

#### Get User Skill Statistics
```http
GET /{username}/skill
```

**Parameters:**
- `username` (path, required): LeetCode username

#### Get User Language Statistics
```http
GET /{username}/language
```

**Parameters:**
- `username` (path, required): LeetCode username

### Problem Endpoints

#### Get Daily Problem
```http
GET /dailyProblem
```

**Response Example:**
```json
{
  "success": true,
  "message": "Daily problem retrieved successfully",
  "data": {
    "date": "2024-01-22",
    "link": "https://leetcode.com/problems/two-sum/",
    "question": {
      "question_id": 1,
      "question_frontend_id": 1,
      "title": "Two Sum",
      "title_slug": "two-sum",
      "content": "<p>Given an array of integers...</p>",
      "difficulty": "Easy",
      "likes": 15234,
      "dislikes": 892,
      "is_paid_only": false,
      "topic_tags": [
        {
          "name": "Array",
          "slug": "array"
        },
        {
          "name": "Hash Table",
          "slug": "hash-table"
        }
      ],
      "hints": ["Use a hash map to store the complement of each number"]
    }
  },
  "timestamp": "2024-01-22T10:30:00Z"
}
```

#### Get Specific Problem
```http
GET /select?titleSlug={titleSlug}
```

**Parameters:**
- `titleSlug` (query, required): Problem title slug (e.g., "two-sum")

#### Get Problems List
```http
GET /problems
```

**Parameters:**
- `categorySlug` (query, optional): Category slug (default: "")
- `limit` (query, optional): Number of problems to return (1-100, default: 50)
- `skip` (query, optional): Number of problems to skip for pagination (default: 0)
- `tags` (query, optional): Comma-separated list of topic tags
- `difficulty` (query, optional): Difficulty level (Easy, Medium, Hard)

**Example:**
```http
GET /problems?difficulty=Medium&tags=array,hash-table&limit=10&skip=0
```

#### Get Problems by Difficulty
```http
GET /problems/difficulty/{difficulty}
```

**Parameters:**
- `difficulty` (path, required): Difficulty level (Easy, Medium, Hard)
- `limit` (query, optional): Number of problems to return (1-100, default: 50)
- `skip` (query, optional): Number of problems to skip for pagination (default: 0)

#### Search Problems
```http
GET /problems/search?q={query}
```

**Parameters:**
- `q` (query, required): Search query string
- `limit` (query, optional): Number of problems to return (1-100, default: 50)
- `skip` (query, optional): Number of problems to skip for pagination (default: 0)

#### Get Random Problem
```http
GET /problems/random
```

**Parameters:**
- `difficulty` (query, optional): Difficulty level filter
- `tags` (query, optional): Comma-separated list of topic tags

#### Get Official Solution
```http
GET /officialSolution?titleSlug={titleSlug}
```

**Parameters:**
- `titleSlug` (query, required): Problem title slug

### Contest Endpoints

#### Get All Contests
```http
GET /contests
```

**Response Example:**
```json
{
  "success": true,
  "message": "All contests retrieved successfully (150 contests)",
  "data": {
    "contests": [
      {
        "contest_id": 123,
        "title": "Weekly Contest 123",
        "title_slug": "weekly-contest-123",
        "start_time": "2024-01-22T10:30:00Z",
        "duration": 5400,
        "is_virtual": false,
        "is_private": false,
        "description": "Weekly programming contest with 4 problems"
      }
    ]
  },
  "timestamp": "2024-01-22T10:30:00Z"
}
```

#### Get Upcoming Contests
```http
GET /contests/upcoming
```

**Parameters:**
- `limit` (query, optional): Number of upcoming contests to return (1-100)

#### Get Past Contests
```http
GET /contests/past
```

**Parameters:**
- `limit` (query, optional): Number of past contests to return (1-100)
- `days_back` (query, optional): Number of days to look back (1-365, default: 30)

#### Search Contests
```http
GET /contests/search?q={query}
```

**Parameters:**
- `q` (query, required): Search query string
- `limit` (query, optional): Number of contests to return (1-100)

## GraphQL API

### Endpoint
```http
POST /graphql
GET /graphql  # GraphQL Playground
```

### Schema Overview

#### Types

**User Type:**
```graphql
type User {
  username: String!
  githubUrl: String
  twitterUrl: String
  linkedinUrl: String
  profile: UserProfile!
  badges: [Badge!]!
}

type UserProfile {
  realName: String
  userAvatar: String!
  ranking: Int!
  reputation: Int!
  countryName: String
  company: String
  school: String
}

type Badge {
  name: String!
  icon: String!
  displayName: String
  creationDate: DateTime
}
```

**Problem Type:**
```graphql
type Problem {
  questionId: Int!
  questionFrontendId: Int!
  title: String!
  titleSlug: String!
  content: String!
  difficulty: String!
  likes: Int!
  dislikes: Int!
  isPaidOnly: Boolean!
  topicTags: [TopicTag!]!
  hints: [String!]!
}

type TopicTag {
  name: String!
  slug: String!
  translatedName: String
}

type DailyProblem {
  date: String!
  link: String!
  question: Problem!
}
```

**Contest Type:**
```graphql
type Contest {
  contestId: Int!
  title: String!
  titleSlug: String!
  startTime: DateTime!
  duration: Int!
  isVirtual: Boolean!
  isPrivate: Boolean!
  description: String
}
```

#### Queries

```graphql
type Query {
  # User queries
  user(username: String!): User
  
  # Problem queries
  dailyProblem: DailyProblem
  problem(titleSlug: String!): Problem
  problems(
    categorySlug: String = ""
    limit: Int = 50
    skip: Int = 0
    tags: [String!]
    difficulty: String
  ): [Problem!]!
  
  # Contest queries
  contests: [Contest!]!
  upcomingContests(limit: Int): [Contest!]!
}
```

### Example Queries

#### Get User with Specific Fields
```graphql
query GetUser($username: String!) {
  user(username: $username) {
    username
    profile {
      ranking
      reputation
      countryName
    }
    badges {
      name
      displayName
    }
  }
}
```

#### Get Daily Problem
```graphql
query GetDailyProblem {
  dailyProblem {
    date
    question {
      title
      difficulty
      topicTags {
        name
        slug
      }
    }
  }
}
```

#### Get Problems with Filtering
```graphql
query GetProblems($difficulty: String, $tags: [String!], $limit: Int) {
  problems(difficulty: $difficulty, tags: $tags, limit: $limit) {
    title
    titleSlug
    difficulty
    likes
    dislikes
    topicTags {
      name
    }
  }
}
```

## Error Codes

### Client Errors (4xx)

| Error Code | HTTP Status | Description |
|------------|-------------|-------------|
| `MISSING_USERNAME` | 400 | Username parameter is missing or invalid |
| `MISSING_TITLE_SLUG` | 400 | titleSlug parameter is missing or invalid |
| `VALIDATION_ERROR` | 400 | Input validation failed |
| `USER_NOT_FOUND` | 404 | User does not exist on LeetCode |
| `PROBLEM_NOT_FOUND` | 404 | Problem does not exist |
| `CONTEST_NOT_FOUND` | 404 | Contest does not exist |
| `NOT_FOUND` | 404 | Endpoint not found |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests from IP |

### Server Errors (5xx)

| Error Code | HTTP Status | Description |
|------------|-------------|-------------|
| `LEETCODE_API_ERROR` | 503 | Error communicating with LeetCode API |
| `LEETCODE_API_UNAVAILABLE` | 503 | LeetCode API is currently unavailable |
| `INTERNAL_ERROR` | 500 | Internal server error |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily unavailable |

## Interactive Documentation

### Swagger UI
Visit `/docs` for interactive API documentation where you can:
- Browse all endpoints
- Test API calls directly
- View request/response schemas
- See example responses

### ReDoc
Visit `/redoc` for alternative documentation with:
- Clean, readable format
- Detailed schema information
- Code examples
- Download OpenAPI spec

### GraphQL Playground
Visit `/graphql` for interactive GraphQL testing:
- Write and test GraphQL queries
- Browse schema documentation
- Auto-completion and syntax highlighting
- Query variables support

## SDKs and Libraries

### JavaScript/TypeScript
```javascript
// Using fetch
const response = await fetch('https://your-api-domain.com/johndoe');
const userData = await response.json();

// Using axios
const { data } = await axios.get('https://your-api-domain.com/johndoe');
```

### Python
```python
# Using httpx
import httpx

async with httpx.AsyncClient() as client:
    response = await client.get('https://your-api-domain.com/johndoe')
    user_data = response.json()

# Using requests
import requests

response = requests.get('https://your-api-domain.com/johndoe')
user_data = response.json()
```

### GraphQL Clients
```javascript
// Using Apollo Client
import { gql, useQuery } from '@apollo/client';

const GET_USER = gql`
  query GetUser($username: String!) {
    user(username: $username) {
      username
      profile { ranking reputation }
    }
  }
`;

const { loading, error, data } = useQuery(GET_USER, {
  variables: { username: 'johndoe' }
});
```

## Best Practices

### Caching
- Responses are cached for 5 minutes
- Use appropriate cache headers
- Consider client-side caching for better performance

### Rate Limiting
- Implement exponential backoff for rate limit errors
- Monitor rate limit headers in responses
- Use GraphQL to reduce number of requests

### Error Handling
- Always check the `success` field in responses
- Use `error_code` for programmatic error handling
- Implement retry logic for transient errors

### Performance
- Use GraphQL to fetch only needed data
- Implement pagination for large datasets
- Use appropriate `limit` parameters

## Support

- **Interactive Docs**: `/docs` and `/redoc` endpoints
- **GraphQL Playground**: `/graphql` endpoint
- **Health Check**: `/health` endpoint for monitoring
- **Repository**: Submit issues and feature requests on GitHub