# LeetCode FastAPI Migration

A Python FastAPI implementation of the LeetCode API with GraphQL support using Strawberry.

![License](https://img.shields.io/badge/License-MIT-green) ![Python](https://img.shields.io/badge/python-3.9%2B-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-v0.104-009688) ![REST API](https://img.shields.io/badge/REST-API-orange)

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- uv (for dependency management)
- Docker (optional, for containerized deployment)

### Installation

1. Clone the repository

2. Install uv (if not already installed):
   ```bash
   # On macOS and Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   
   # On Windows
   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
   
   # Or using pip
   pip install uv
   ```

3. Install dependencies:
   ```bash
   make install
   ```

4. Copy environment configuration:
   ```bash
   cp .env.example .env
   ```

5. Run the development server:
   ```bash
   make dev
   ```

The API will be available at:
- **REST API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **GraphQL Playground**: http://localhost:8000/graphql
- **Health Check**: http://localhost:8000/health

## 📦 Dependency Management with uv

This project uses [uv](https://github.com/astral-sh/uv), a fast Python package manager written in Rust. uv is 10-100x faster than traditional tools like pip and Poetry.

### Common Commands

```bash
# Install all dependencies (including dev dependencies)
uv sync

# Install only production dependencies
uv sync --no-dev

# Add a new dependency
uv add <package-name>

# Add a development dependency
uv add --dev <package-name>

# Remove a dependency
uv remove <package-name>

# Update dependencies
uv lock --upgrade

# Run a command in the virtual environment
uv run <command>

# List installed packages
uv pip list

# Show package information
uv pip show <package-name>
```

### Why uv?

- **Fast**: 10-100x faster than pip and Poetry for dependency resolution and installation
- **Modern**: Built with Rust for performance and reliability
- **Standard**: Uses PEP 621 standard `pyproject.toml` format
- **Deterministic**: Generates `uv.lock` for reproducible builds
- **Compatible**: Drop-in replacement for pip, pip-tools, and virtualenv

## 📚 Documentation

### Complete Documentation Suite
- **[Migration Guide](docs/MIGRATION_GUIDE.md)** - Step-by-step migration from TypeScript API
- **[API Compatibility Matrix](docs/API_COMPATIBILITY_MATRIX.md)** - Detailed compatibility analysis
- **[Technical Differences](docs/DIFFERENCES_TYPESCRIPT_PYTHON.md)** - Architecture and implementation comparison
- **[Complete API Reference](docs/API_DOCUMENTATION.md)** - Full API documentation with examples
- **[Logging Guide](docs/LOGGING.md)** - Comprehensive logging configuration and usage
- **[Exception Handling](docs/EXCEPTION_HANDLING.md)** - Error handling patterns and best practices

### Interactive Documentation
- **Swagger UI**: `/docs` - Interactive API testing and exploration
- **ReDoc**: `/redoc` - Clean, readable API documentation
- **GraphQL Playground**: `/graphql` - Interactive GraphQL query interface

## ✨ Features

### Core Features
- **100% Backward Compatible**: All existing TypeScript API endpoints work unchanged
- **FastAPI**: Modern, fast web framework with automatic validation
- **GraphQL**: Strawberry GraphQL integration alongside REST endpoints
- **Type Safety**: Full type hints and Pydantic models
- **Async Support**: Native asynchronous request handling

### Enhanced Features
- **Auto-Generated Docs**: Interactive OpenAPI/Swagger documentation
- **Advanced Error Handling**: Structured error codes and detailed messages
- **Response Caching**: Built-in caching with configurable TTL
- **Rate Limiting**: IP-based rate limiting with customizable rules
- **Health Monitoring**: Comprehensive health check endpoints

### Developer Experience
- **Property-Based Testing**: Comprehensive test suite with Hypothesis
- **Docker Support**: Containerized deployment ready
- **Hot Reload**: Development server with automatic reloading
- **Configuration Management**: Environment-based configuration with validation

## 🏗️ Project Structure - High Level Overview

```
app/
├── main.py                 # FastAPI application entry point
├── api/routes/             # REST API endpoints
├── core/                   # Configuration & dependencies
├── services/               # Business logic layer
├── models/                 # Pydantic data models
├── clients/                # External API clients
├── middleware/             # Custom middleware
├── formatters/             # Data transformation
├── graphql/                # GraphQL schema & resolvers
├── queries/                # GraphQL query definitions
└── security/               # Security & monitoring

tests/                      # Test suites
docs/                       # API documentation
scripts/                    # Utility scripts
```

## 🔄 Migration from TypeScript

### Zero-Risk Migration
The Python FastAPI implementation maintains **100% backward compatibility**:

- ✅ **Same Endpoints**: All URLs and parameters identical
- ✅ **Same Response Format**: Identical JSON structure
- ✅ **Same Behavior**: Identical business logic and validation
- ✅ **No Code Changes**: Existing client code works unchanged

### Migration Steps
1. **Update Base URL**: Point to new Python API endpoint
2. **Test Compatibility**: Verify existing functionality works
3. **Explore New Features**: Optionally use GraphQL and enhanced features

See the [Migration Guide](docs/MIGRATION_GUIDE.md) for detailed instructions.

## 🚀 API Examples

### REST API
```bash
# Get user profile
curl https://your-api-domain.com/johndoe

# Get daily problem
curl https://your-api-domain.com/dailyProblem

# Get problems with filtering
curl "https://your-api-domain.com/problems?difficulty=Medium&limit=10"

# Get contests
curl https://your-api-domain.com/contests
```

### GraphQL API
```graphql
# Get user with specific fields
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

# Get daily problem
query {
  dailyProblem {
    date
    question {
      title
      difficulty
      topicTags {
        name
      }
    }
  }
}
```

## 🐳 Docker Deployment

The Docker image uses uv for fast, efficient dependency installation.

### Quick Start
```bash
# Build and run
make docker-build
make docker-run

# Development with hot reload
make docker-dev
```

### Manual Docker Commands
```bash
# Build image
docker build -t leetcode-api-python .

# Run container
docker run -p 8000:8000 leetcode-api-python

# Run with environment file
docker run -p 8000:8000 --env-file .env leetcode-api-python
```

### Docker Benefits with uv

- **Faster builds**: uv's speed significantly reduces Docker build times
- **Smaller images**: No Poetry installation needed, reducing image size
- **Better caching**: Multi-stage builds with optimized layer caching
- **Reproducible**: `uv.lock` ensures consistent builds across environments

## 🧪 Development

All development commands use uv under the hood via the Makefile. You don't need to prefix commands with `uv run` when using make targets.

### Code Quality
```bash
# Format code
make format

# Run linting
make lint

# Type checking
make type-check
```

### Testing
```bash
# Run all tests
make test

# Run specific test types
make test-unit        # Unit tests only
make test-integration # Integration tests only
make test-property    # Property-based tests only

# Run with coverage
make test-cov
```

### Pre-commit Hooks
```bash
# Install pre-commit hooks
make pre-commit-install

# Run pre-commit manually
make pre-commit-run
```

## 🔄 Migration from Poetry to uv

This project has been migrated from Poetry to uv for improved performance and modern tooling.

### For Existing Developers

If you previously used Poetry with this project:

1. **Remove Poetry artifacts** (optional):
   ```bash
   rm -rf .venv poetry.lock
   ```

2. **Install uv** (see installation instructions above)

3. **Install dependencies with uv**:
   ```bash
   make install
   ```

4. **Update your workflow**:
   - Replace `poetry run <command>` with `uv run <command>` (or use make targets)
   - Replace `poetry add <package>` with `uv add <package>`
   - Replace `poetry install` with `uv sync`

### Key Differences

| Operation | Poetry | uv |
|-----------|--------|-----|
| Install dependencies | `poetry install` | `uv sync` |
| Add dependency | `poetry add <pkg>` | `uv add <pkg>` |
| Add dev dependency | `poetry add --group dev <pkg>` | `uv add --dev <pkg>` |
| Remove dependency | `poetry remove <pkg>` | `uv remove <pkg>` |
| Run command | `poetry run <cmd>` | `uv run <cmd>` |
| Update lockfile | `poetry lock` | `uv lock` |
| List packages | `poetry show` | `uv pip list` |

### Benefits of uv

- **10-100x faster** dependency resolution and installation
- **Standard format**: Uses PEP 621 `[project]` section in `pyproject.toml`
- **Better caching**: Intelligent caching across projects
- **Smaller footprint**: No separate Poetry installation needed in Docker
- **Active development**: Modern tooling by Astral (creators of Ruff)

## ⚙️ Configuration

Configuration is managed through environment variables and the `app/core/settings.py` module.

### Key Settings
```bash
# API Configuration
DEBUG=false
API_TITLE="LeetCode API"
API_VERSION="2.0.0"

# Feature Toggles
ENABLE_CACHING=true
ENABLE_RATE_LIMITING=true
ENABLE_GRAPHQL=true

# Performance Settings
CACHE_TTL=300                    # Cache time-to-live (seconds)
RATE_LIMIT_REQUESTS=120          # Requests per hour
RATE_LIMIT_WINDOW=3600           # Rate limit window (seconds)

# LeetCode API
LEETCODE_GRAPHQL_URL="https://leetcode.com/graphql"
LEETCODE_REFERER="https://leetcode.com"
```

## 📊 Performance & Monitoring

### Built-in Monitoring
- **Health Check**: `/health` endpoint for service monitoring
- **Metrics**: Built-in performance and usage metrics
- **Logging**: Structured logging with configurable levels
- **Rate Limiting**: Automatic rate limit monitoring and enforcement

### Performance Features
- **Async Processing**: Native async/await for better concurrency
- **Response Caching**: Intelligent caching reduces external API calls
- **Connection Pooling**: Efficient HTTP client with connection reuse
- **Request Validation**: Automatic input validation with Pydantic

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

### Development Guidelines
- Follow PEP 8 style guidelines
- Add type hints to all functions
- Write tests for new functionality
- Update documentation for API changes
- Use conventional commit messages

## � Credits & Attribution

This project is a modern migration from TypeScript to Python FastAPI, inspired by and forked from the excellent work of:

**[Alfaarghya's alfa-leetcode-api](https://github.com/alfaarghya/alfa-leetcode-api)**
- Original TypeScript/Node.js implementation
- Foundation and API design

This Python FastAPI version maintains API compatibility while providing a Pythonic implementation with enhanced features like GraphQL support, improved type safety, and better async handling.

## �📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔗 Links

- **Original TypeScript API**: [README.md](README.md)
- **Interactive API Docs**: `/docs` endpoint
- **GraphQL Playground**: `/graphql` endpoint
- **Health Status**: `/health` endpoint
- **Complete Documentation**: [docs/](docs/) directory

## 🆘 Support

- **Documentation**: Check the [docs/](docs/) directory for comprehensive guides
- **Interactive Testing**: Use `/docs` and `/graphql` endpoints for API exploration
- **Health Monitoring**: Use `/health` endpoint to verify service status
- **Issues**: Report bugs and request features on GitHub

---

**Migration Note**: This Python implementation maintains 100% compatibility with the original TypeScript API while providing significant enhancements. See the [Migration Guide](docs/MIGRATION_GUIDE.md) for seamless transition instructions.