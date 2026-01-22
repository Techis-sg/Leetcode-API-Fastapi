# Deployment Guide

This guide covers deployment options for the LeetCode FastAPI application.

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Python 3.11+ (for local development)
- Git

### Environment Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd leetcode-fastapi-migration
   ```

2. **Set up environment variables**
   ```bash
   # Linux/macOS
   ./scripts/setup_environment.sh
   
   # Windows
   copy .env.example .env
   # Edit .env file manually
   ```

## Deployment Options

### 1. Development Deployment

For local development with hot reload:

**Linux/macOS:**
```bash
./scripts/deploy_development.sh
```

**Windows:**
```batch
scripts\deploy_development.bat
```

**Manual Docker Compose:**
```bash
docker-compose -f docker-compose.python.yml --profile dev up -d
```

**Features:**
- Hot reload enabled
- Debug mode on
- Caching and rate limiting disabled
- Redis available for testing
- Accessible at: http://localhost:8001

### 2. Production Deployment

For production environment:

**Linux/macOS:**
```bash
./scripts/deploy_production.sh
```

**Windows:**
```batch
scripts\deploy_production.bat
```

**Manual Docker Compose:**
```bash
docker-compose -f docker-compose.python.yml up -d leetcode-fastapi
```

**Features:**
- Optimized production build
- Security hardening
- Caching and rate limiting enabled
- Health checks configured
- Accessible at: http://localhost:8000

### 3. Production with Nginx

For production with reverse proxy:

**Linux/macOS:**
```bash
./scripts/deploy_with_nginx.sh
```

**Manual Docker Compose:**
```bash
docker-compose -f docker-compose.python.yml --profile nginx up -d
```

**Features:**
- Nginx reverse proxy
- SSL/TLS termination
- Rate limiting at proxy level
- Load balancing ready
- Accessible at: http://localhost (port 80)

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DEBUG` | `false` | Enable debug mode |
| `API_TITLE` | `"LeetCode API"` | API title in documentation |
| `API_VERSION` | `"2.0.0"` | API version |
| `ENABLE_CACHING` | `true` | Enable response caching |
| `ENABLE_RATE_LIMITING` | `true` | Enable rate limiting |
| `ENABLE_GRAPHQL` | `true` | Enable GraphQL endpoint |
| `CACHE_TTL` | `300` | Cache TTL in seconds |
| `RATE_LIMIT_REQUESTS` | `120` | Requests per hour per IP |
| `RATE_LIMIT_WINDOW` | `3600` | Rate limit window in seconds |
| `LEETCODE_GRAPHQL_URL` | `https://leetcode.com/graphql` | LeetCode API URL |
| `LEETCODE_REFERER` | `https://leetcode.com` | Referer header for LeetCode |

### Docker Compose Profiles

- **Default**: Production service only
- **dev**: Development service with Redis
- **nginx**: Production service with Nginx proxy
- **redis**: Redis service for caching

### Secrets Management

Initialize secrets management:
```bash
./scripts/manage_secrets.sh init
```

Add secrets:
```bash
./scripts/manage_secrets.sh add SECRET_NAME
```

List secrets:
```bash
./scripts/manage_secrets.sh list
```

## Health Checks

All deployments include health checks:

- **Endpoint**: `/health`
- **Interval**: 30 seconds
- **Timeout**: 10 seconds
- **Retries**: 3

Check service health:
```bash
curl http://localhost:8000/health
```

## Monitoring

### Service Status

Check running services:
```bash
docker-compose -f docker-compose.python.yml ps
```

### Logs

View logs:
```bash
# All services
docker-compose -f docker-compose.python.yml logs

# Specific service
docker-compose -f docker-compose.python.yml logs leetcode-fastapi

# Follow logs
docker-compose -f docker-compose.python.yml logs -f
```

### Metrics

Access built-in metrics:
- **API Documentation**: `/docs`
- **GraphQL Playground**: `/graphql`
- **OpenAPI Schema**: `/openapi.json`

## Scaling

### Horizontal Scaling

Scale the FastAPI service:
```bash
docker-compose -f docker-compose.python.yml up -d --scale leetcode-fastapi=3
```

### Load Balancing

The Nginx configuration supports multiple backend instances:
```nginx
upstream fastapi_backend {
    server leetcode-fastapi_1:8000;
    server leetcode-fastapi_2:8000;
    server leetcode-fastapi_3:8000;
}
```

## Security

### Production Security Checklist

- [ ] Use HTTPS in production
- [ ] Set strong `SECRET_KEY`
- [ ] Configure proper CORS origins
- [ ] Enable rate limiting
- [ ] Use non-root Docker user
- [ ] Keep dependencies updated
- [ ] Monitor security logs

### SSL/TLS Configuration

For production HTTPS:

1. **Obtain SSL certificates**
   ```bash
   # Let's Encrypt example
   certbot certonly --webroot -w /var/www/html -d your-domain.com
   ```

2. **Update Nginx configuration**
   ```bash
   # Copy certificates to nginx/ssl/
   cp /etc/letsencrypt/live/your-domain.com/fullchain.pem nginx/ssl/cert.pem
   cp /etc/letsencrypt/live/your-domain.com/privkey.pem nginx/ssl/key.pem
   ```

3. **Enable HTTPS in nginx.conf**
   Uncomment the HTTPS server block and update domain name.

## Troubleshooting

### Common Issues

1. **Port already in use**
   ```bash
   # Check what's using the port
   netstat -tulpn | grep :8000
   
   # Stop conflicting services
   docker-compose -f docker-compose.python.yml down
   ```

2. **Permission denied**
   ```bash
   # Fix script permissions (Linux/macOS)
   chmod +x scripts/*.sh
   ```

3. **Docker build fails**
   ```bash
   # Clean Docker cache
   docker system prune -a
   
   # Rebuild without cache
   docker-compose -f docker-compose.python.yml build --no-cache
   ```

4. **Service unhealthy**
   ```bash
   # Check logs
   docker-compose -f docker-compose.python.yml logs leetcode-fastapi
   
   # Check container status
   docker-compose -f docker-compose.python.yml ps
   ```

### Debug Mode

Enable debug mode for troubleshooting:
```bash
# Set in .env file
DEBUG=true

# Or set environment variable
export DEBUG=true
docker-compose -f docker-compose.python.yml up -d
```

### Performance Issues

1. **Check resource usage**
   ```bash
   docker stats
   ```

2. **Monitor API performance**
   ```bash
   # Test endpoint response time
   curl -w "@curl-format.txt" -o /dev/null -s http://localhost:8000/health
   ```

3. **Enable caching**
   ```bash
   # In .env file
   ENABLE_CACHING=true
   CACHE_TTL=300
   ```

## Backup and Recovery

### Backup Configuration

```bash
# Backup environment and configuration
tar -czf backup-$(date +%Y%m%d).tar.gz .env nginx/ scripts/

# Backup with secrets (encrypted)
./scripts/manage_secrets.sh backup
```

### Recovery

```bash
# Restore configuration
tar -xzf backup-20240122.tar.gz

# Restore secrets
./scripts/manage_secrets.sh restore secrets_backup_20240122.tar.gz.gpg
```

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy to production
        run: |
          ./scripts/deploy_production.sh
        env:
          DEBUG: false
          ENABLE_CACHING: true
          ENABLE_RATE_LIMITING: true
```

### Docker Registry

Push to registry:
```bash
# Build and tag
docker build -f Dockerfile.python -t your-registry/leetcode-fastapi:latest .

# Push
docker push your-registry/leetcode-fastapi:latest
```

## Support

For deployment issues:

1. Check the logs first
2. Verify environment configuration
3. Test health endpoints
4. Review this documentation
5. Check GitHub issues

## Next Steps

After successful deployment:

1. **Configure monitoring** (Prometheus, Grafana)
2. **Set up logging** (ELK stack, Fluentd)
3. **Implement backup strategy**
4. **Configure alerts**
5. **Performance testing**
6. **Security audit**