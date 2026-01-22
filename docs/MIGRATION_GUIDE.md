# Migration Guide: TypeScript to Python FastAPI

This guide helps you migrate from the original TypeScript LeetCode API to the new Python FastAPI implementation.

## Overview

The Python FastAPI implementation maintains **100% backward compatibility** with the original TypeScript version while providing additional features and improvements.

## Key Differences

### Technology Stack

| Component | TypeScript Version | Python Version |
|-----------|-------------------|----------------|
| **Runtime** | Node.js | Python 3.9+ |
| **Framework** | Express.js | FastAPI |
| **GraphQL** | Not available | Strawberry GraphQL |
| **Type System** | TypeScript | Python type hints + Pydantic |
| **Async Support** | Callbacks/Promises | Native async/await |
| **Documentation** | Basic | Auto-generated OpenAPI/Swagger |
| **Testing** | Jest | pytest + Hypothesis (property-based) |
| **Validation** | Manual | Automatic with Pydantic |

### New Features in Python Version

#### 1. GraphQL Support
- **Endpoint**: `/graphql`
- **Interactive Playground**: Available at `/graphql` in browser
- **Flexible Queries**: Query exactly the data you need
- **Type Safety**: Full GraphQL schema with introspection

```graphql
# Example GraphQL query
query GetUserData($username: String!) {
  user(username: $username) {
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

#### 2. Enhanced Documentation
- **Swagger UI**: Interactive API documentation at `/docs`
- **ReDoc**: Alternative documentation at `/redoc`
- **Response Examples**: Comprehensive examples for all endpoints
- **Error Documentation**: Detailed error codes and responses

#### 3. Improved Error Handling
- **Structured Errors**: Consistent error response format
- **Error Codes**: Machine-readable error codes for programmatic handling
- **Detailed Messages**: More descriptive error messages
- **Debug Information**: Optional debug details in development mode

#### 4. Advanced Features
- **Response Caching**: Built-in caching with configurable TTL
- **Rate Limiting**: IP-based rate limiting with customizable limits
- **Health Checks**: Comprehensive health monitoring endpoints
- **Metrics**: Built-in performance and usage metrics

## API Compatibility

### Endpoint Compatibility

All original endpoints are fully supported with identical behavior:

| Original Endpoint | Python Endpoint | Status | Notes |
|------------------|-----------------|--------|-------|
| `/:username` | `/:username` | ✅ Identical | Same response format |
| `/:username/badges` | `/:username/badges` | ✅ Identical | Same response format |
| `/:username/solved` | `/:username/solved` | ✅ Identical | Same response format |
| `/:username/contest` | `/:username/contest` | ✅ Identical | Same response format |
| `/:username/submission` | `/:username/submission` | ✅ Identical | Same response format |
| `/dailyProblem` | `/dailyProblem` | ✅ Identical | Same response format |
| `/select` | `/select` | ✅ Identical | Same response format |
| `/problems` | `/problems` | ✅ Identical | Same response format |
| `/contests` | `/contests` | ✅ Identical | Same response format |

### Response Format Compatibility

The Python version maintains the exact same response structure:

```json
{
  "success": true,
  "message": "Success message",
  "data": { ... },
  "timestamp": "2024-01-22T10:30:00Z"
}
```

### Query Parameter Compatibility

All query parameters work identically:

- `limit` - Number of items to return
- `skip` - Number of items to skip for pagination
- `tags` - Comma-separated topic tags
- `difficulty` - Problem difficulty filter
- `year` - Year filter for calendar data

## Migration Steps

### 1. Update Base URL

Replace your base URL with the new Python API endpoint:

```javascript
// Before (TypeScript)
const baseURL = 'https://alfa-leetcode-api.onrender.com';

// After (Python)
const baseURL = 'https://your-python-api-domain.com';
```

### 2. No Code Changes Required

Since the API is 100% backward compatible, **no changes to your existing code are required**. All endpoints, parameters, and response formats remain identical.

### 3. Optional: Leverage New Features

#### Use GraphQL for Flexible Queries

```javascript
// REST API (works as before)
const response = await fetch(`${baseURL}/johndoe`);
const userData = await response.json();

// GraphQL (new option)
const graphqlQuery = `
  query {
    user(username: "johndoe") {
      username
      profile { ranking reputation }
    }
  }
`;

const graphqlResponse = await fetch(`${baseURL}/graphql`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ query: graphqlQuery })
});
```

#### Handle Enhanced Error Responses

```javascript
// Enhanced error handling (optional)
try {
  const response = await fetch(`${baseURL}/invalid-user`);
  const data = await response.json();
  
  if (!data.success) {
    // New: Use error_code for programmatic handling
    switch (data.error_code) {
      case 'USER_NOT_FOUND':
        console.log('User does not exist');
        break;
      case 'RATE_LIMIT_EXCEEDED':
        console.log('Too many requests, try again later');
        break;
      default:
        console.log('Unknown error:', data.message);
    }
  }
} catch (error) {
  console.error('Network error:', error);
}
```

## Performance Improvements

### Response Times
- **Faster Processing**: Python async/await provides better concurrency
- **Caching**: Built-in response caching reduces API calls to LeetCode
- **Connection Pooling**: Efficient HTTP client with connection reuse

### Rate Limiting
- **Intelligent Limits**: 120 requests per hour per IP (configurable)
- **Graceful Degradation**: Clear rate limit headers and responses
- **Bypass Options**: Configurable rate limiting for different environments

## Development and Testing

### Local Development

```bash
# Clone the repository
git clone <repository-url>
cd leetcode-fastapi-migration

# Install dependencies
pip install poetry
poetry install

# Run development server
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Docker Deployment

```bash
# Build Docker image
docker build -t leetcode-api-python .

# Run container
docker run -p 8000:8000 leetcode-api-python
```

### Testing Your Migration

1. **Endpoint Testing**: Use the same test cases against both APIs
2. **Response Validation**: Compare response structures and data
3. **Performance Testing**: Measure response times and throughput
4. **Error Handling**: Test error scenarios and edge cases

## Troubleshooting

### Common Issues

#### 1. Different Response Times
**Issue**: Python API responds faster/slower than TypeScript version
**Solution**: This is expected due to different runtime characteristics. Both APIs cache responses for consistent performance.

#### 2. Additional Fields in Responses
**Issue**: Python API returns extra fields like `timestamp`
**Solution**: These additional fields are safe to ignore. Your existing code will continue to work.

#### 3. Error Response Format
**Issue**: Error responses have additional fields
**Solution**: The core error information (`success`, `message`) remains the same. Additional fields like `error_code` are optional enhancements.

### Getting Help

1. **Documentation**: Check `/docs` endpoint for interactive API documentation
2. **Health Check**: Use `/health` endpoint to verify API status
3. **GraphQL Playground**: Use `/graphql` for interactive query testing
4. **Issues**: Report issues on the project repository

## Rollback Plan

If you need to rollback to the TypeScript version:

1. **No Code Changes**: Your existing code works with both versions
2. **URL Change**: Simply change the base URL back to the TypeScript API
3. **Feature Loss**: You'll lose GraphQL and enhanced documentation features
4. **Data Consistency**: Both APIs use the same LeetCode backend, so data remains consistent

## Next Steps

1. **Test Migration**: Verify your application works with the Python API
2. **Monitor Performance**: Compare response times and error rates
3. **Explore GraphQL**: Consider using GraphQL for more efficient data fetching
4. **Update Documentation**: Update your API documentation to reference the new features
5. **Gradual Migration**: Consider a gradual migration with traffic splitting

## Support

For migration support and questions:

- **Documentation**: `/docs` endpoint
- **Health Status**: `/health` endpoint  
- **GraphQL Playground**: `/graphql` endpoint
- **Repository Issues**: Submit issues on the project repository

The Python FastAPI implementation provides a seamless migration path while offering significant improvements in performance, documentation, and developer experience.