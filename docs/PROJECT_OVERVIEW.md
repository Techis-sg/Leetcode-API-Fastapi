# LeetCode API - Project Overview

## What This Project Is About

This project is a **comprehensive LeetCode API** that provides programmatic access to LeetCode user profiles, problems, contests, and statistics. It started as a TypeScript/Node.js application and is currently being migrated to **Python FastAPI** with **Strawberry GraphQL** integration.

The API serves as a bridge between developers and LeetCode's internal GraphQL API, offering both **REST** and **GraphQL** interfaces with proper documentation, caching, rate limiting, and error handling.

## Why This Project Was Made

The project was created to address a significant gap in the developer ecosystem:

1. **Lack of Official API**: LeetCode doesn't provide a comprehensive public API for accessing user data and problem information
2. **Poor Documentation**: The existing LeetCode GraphQL endpoint lacks proper documentation
3. **Developer Need**: Many developers wanted to build portfolio websites, progress trackers, and analytics tools using their LeetCode data
4. **Integration Challenges**: Existing solutions were fragmented and didn't provide consistent, reliable access to LeetCode data

## Project Architecture & Technologies

### Current State: Dual Implementation

The project currently maintains both implementations:

- **Original**: TypeScript/Node.js with Express.js (production-ready)
- **Migration**: Python FastAPI with Strawberry GraphQL (in development)

### Core Technologies Used

#### Backend Framework
- **FastAPI** ([docs](https://fastapi.tiangolo.com/)) - Modern, fast Python web framework
  - **Why chosen**: Automatic OpenAPI documentation, excellent async support, type hints integration, high performance
  - **What it does**: Handles HTTP routing, request/response processing, automatic validation, and API documentation generation
  - **Used for**: All REST endpoints, middleware integration, dependency injection

#### GraphQL Implementation  
- **Strawberry GraphQL** ([docs](https://strawberry.rocks/)) - Modern GraphQL library for Python
  - **Why chosen**: Native Python type hints support, FastAPI integration, modern async/await patterns
  - **What it does**: Provides GraphQL schema definition, query resolution, and type system
  - **Used for**: GraphQL endpoint at `/graphql`, type definitions, query resolvers, GraphQL playground

#### Data Validation & Serialization
- **Pydantic** ([docs](https://docs.pydantic.dev/)) - Data validation using Python type hints
  - **Why chosen**: Excellent FastAPI integration, automatic validation, JSON serialization, clear error messages
  - **What it does**: Validates input data, serializes responses, provides type safety
  - **Used for**: All data models (User, Problem, Contest), request/response validation, settings management

#### HTTP Client
- **HTTPX** ([docs](https://www.python-httpx.org/)) - Async HTTP client for Python
  - **Why chosen**: Full async support, HTTP/2 support, excellent performance, requests-like API
  - **What it does**: Makes HTTP requests to LeetCode's GraphQL API
  - **Used for**: All communication with LeetCode backend, handles timeouts, retries, and error handling

#### Configuration Management
- **Pydantic Settings** ([docs](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)) - Settings management with environment variables
  - **Why chosen**: Type-safe configuration, environment variable support, validation
  - **What it does**: Manages all application configuration, feature toggles, API keys
  - **Used for**: Centralized settings, environment-based configuration, feature flags

#### Development Tools
- **Poetry** ([docs](https://python-poetry.org/)) - Dependency management and packaging
  - **Why chosen**: Modern dependency resolution, virtual environment management, lock files
  - **What it does**: Manages Python dependencies, virtual environments, and packaging
  - **Used for**: Dependency management, virtual environment creation, build process

#### Testing Framework
- **Pytest** ([docs](https://docs.pytest.org/)) - Testing framework
  - **Why chosen**: Excellent async support, powerful fixtures, extensive plugin ecosystem
  - **What it does**: Runs unit tests, integration tests, and property-based tests
  - **Used for**: All testing, with plugins for async (`pytest-asyncio`), HTTP mocking (`pytest-httpx`), coverage (`pytest-cov`)

- **Hypothesis** ([docs](https://hypothesis.readthedocs.io/)) - Property-based testing
  - **Why chosen**: Generates test cases automatically, finds edge cases, ensures correctness properties
  - **What it does**: Creates random test data to verify universal properties
  - **Used for**: Property-based testing of data transformations, API compatibility, error handling

#### Code Quality Tools
- **Black** ([docs](https://black.readthedocs.io/)) - Code formatter
- **isort** ([docs](https://pycqa.github.io/isort/)) - Import sorting
- **Flake8** ([docs](https://flake8.pycqa.org/)) - Linting
- **MyPy** ([docs](https://mypy.readthedocs.io/)) - Static type checking

#### Original TypeScript Stack
- **Express.js** ([docs](https://expressjs.com/)) - Web framework
- **Axios** ([docs](https://axios-http.com/)) - HTTP client  
- **TypeScript** ([docs](https://www.typescriptlang.org/)) - Type-safe JavaScript
- **Biome** ([docs](https://biomejs.dev/)) - Linting and formatting
- **Vitest** ([docs](https://vitest.dev/)) - Testing framework

### Model Context Protocol (MCP) Integration

The project includes **MCP server** integration for AI assistants:

- **@modelcontextprotocol/sdk** ([docs](https://modelcontextprotocol.io/)) - MCP SDK for TypeScript
  - **Why chosen**: Enables AI assistants to access LeetCode data as tools
  - **What it does**: Exposes LeetCode API functionality as MCP tools for Claude Desktop, Cursor, etc.
  - **Used for**: AI assistant integration, tool-based LeetCode data access

## How Things Work

### Data Flow Architecture

```
Client Request → FastAPI Router → Middleware Stack → Service Layer → LeetCode GraphQL API
                     ↓                ↓                ↓                    ↓
              Response Middleware ← Data Formatter ← Raw Response ← GraphQL Response
```

### Key Components

#### 1. **Middleware Stack**
- **Response Middleware**: Standardizes all API responses with consistent format
- **Rate Limiting**: Prevents API abuse (120 requests/hour per IP)
- **Caching**: Reduces LeetCode API calls (5-minute TTL)
- **CORS**: Enables cross-origin requests

#### 2. **Service Layer**
- **UserService**: Handles user profiles, badges, submissions, contest history
- **ProblemService**: Manages daily problems, problem lists, individual problems
- **ContestService**: Processes contest data, rankings, upcoming contests

#### 3. **Data Processing**
- **LeetCode GraphQL Client**: Communicates with LeetCode's internal API
- **Data Formatters**: Transform raw LeetCode responses into structured models
- **Pydantic Models**: Ensure type safety and validation

#### 4. **API Interfaces**
- **REST Endpoints**: Traditional HTTP endpoints with full backward compatibility
- **GraphQL Endpoint**: Flexible querying with Strawberry GraphQL schema
- **OpenAPI Documentation**: Auto-generated docs at `/docs` and `/redoc`

### What's Implemented

#### User Endpoints
- User profiles with ranking, reputation, and personal information
- Badge collections and achievements
- Submission history (all submissions and accepted only)
- Contest participation and rankings
- Programming language statistics
- Skill/topic statistics
- Submission calendar with yearly data

#### Problem Endpoints  
- Daily coding challenge
- Individual problem details with solutions
- Problem lists with filtering (difficulty, tags, search)
- Official LeetCode solutions
- Problem metadata (likes, dislikes, difficulty, topics)

#### Contest Endpoints
- All contests (past and upcoming)
- Contest details and rankings
- User contest history and performance

#### Advanced Features
- **Caching**: 5-minute response caching for performance
- **Rate Limiting**: IP-based limits to prevent abuse
- **Error Handling**: Comprehensive error responses with proper HTTP codes
- **Validation**: Input validation using Pydantic models
- **Documentation**: Auto-generated OpenAPI/Swagger documentation
- **GraphQL**: Full GraphQL interface with introspection and playground

### Configuration & Deployment

#### Environment Configuration
The application uses environment-based configuration through `.env` files:

```bash
# Feature toggles
ENABLE_CACHING=true
ENABLE_RATE_LIMITING=true  
ENABLE_GRAPHQL=true

# Performance settings
CACHE_TTL=300
RATE_LIMIT_REQUESTS=120
RATE_LIMIT_WINDOW=3600

# API settings
DEBUG=false
API_TITLE="LeetCode API"
API_VERSION="2.0.0"
```

#### Docker Support
- **Development**: `docker-compose.yml` for local development with hot reload
- **Production**: Multi-stage Dockerfile for optimized production builds
- **Python Version**: `Dockerfile.python` for Python FastAPI deployment

#### Deployment Options
- **Render**: Current production deployment (original TypeScript version)
- **Docker**: Containerized deployment with Docker Compose
- **Local**: Development server with hot reload

## Learning Aspects

### Architecture Patterns
- **Layered Architecture**: Clear separation between presentation, business, and data layers
- **Dependency Injection**: FastAPI's dependency system for testable, modular code
- **Middleware Pattern**: Cross-cutting concerns handled through middleware
- **Repository Pattern**: Service layer abstracts data access

### Python Best Practices
- **Type Hints**: Full type annotation throughout the codebase
- **Async/Await**: Modern async programming patterns
- **Pydantic Models**: Data validation and serialization
- **Settings Management**: Environment-based configuration

### API Design
- **RESTful Design**: Proper HTTP methods, status codes, and resource naming
- **GraphQL Schema**: Type-safe, flexible query interface
- **Error Handling**: Consistent error responses with proper HTTP codes
- **Documentation**: Auto-generated, comprehensive API documentation

### Testing Strategies
- **Unit Testing**: Component-level testing with mocks
- **Integration Testing**: End-to-end API testing
- **Property-Based Testing**: Universal correctness properties with Hypothesis
- **Security Testing**: OWASP API security validation

### Performance Optimization
- **Caching Strategy**: Response caching with configurable TTL
- **Rate Limiting**: Prevents abuse and ensures fair usage
- **Async Processing**: Non-blocking I/O for better performance
- **Connection Pooling**: Efficient HTTP client management

## Migration Context

This project represents a **strategic migration** from TypeScript to Python:

### Why Migrate?
1. **Python Ecosystem**: Better data science and ML integration capabilities
2. **Type Safety**: Pydantic provides excellent runtime type validation
3. **Performance**: FastAPI offers superior performance for API workloads
4. **Maintainability**: Python's readability and extensive tooling
5. **GraphQL Integration**: Strawberry provides better GraphQL development experience

### Migration Strategy
- **Backward Compatibility**: 100% API compatibility maintained
- **Incremental Migration**: Both versions run in parallel during transition
- **Feature Parity**: All original features implemented in Python version
- **Enhanced Features**: Additional capabilities like comprehensive GraphQL support

### Current Status
The Python migration is approximately **90% complete** with:
- ✅ Core infrastructure and middleware
- ✅ All REST endpoints implemented
- ✅ GraphQL schema and resolvers
- ✅ Comprehensive testing framework
- 🔄 Final testing and security validation
- 🔄 Production deployment preparation

This project serves as an excellent example of modern API development, showcasing best practices in Python web development, API design, testing strategies, and system architecture.