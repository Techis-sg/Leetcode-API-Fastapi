#!/bin/bash

# Production deployment script for LeetCode FastAPI
set -e

echo "🚀 Starting production deployment..."

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "📝 Please edit .env file with your production settings before continuing."
    exit 1
fi

# Validate environment variables
echo "🔍 Validating environment configuration..."
source .env

required_vars=("DEBUG" "ENABLE_CACHING" "ENABLE_RATE_LIMITING" "ENABLE_GRAPHQL")
for var in "${required_vars[@]}"; do
    if [ -z "${!var}" ]; then
        echo "❌ Required environment variable $var is not set"
        exit 1
    fi
done

echo "✅ Environment validation passed"

# Build and start production services
echo "🏗️  Building production Docker images..."
docker-compose -f docker-compose.python.yml build --no-cache leetcode-fastapi

echo "🔄 Stopping existing containers..."
docker-compose -f docker-compose.python.yml down

echo "🚀 Starting production services..."
docker-compose -f docker-compose.python.yml up -d leetcode-fastapi

# Wait for service to be healthy
echo "⏳ Waiting for service to be healthy..."
timeout=60
counter=0
while [ $counter -lt $timeout ]; do
    if docker-compose -f docker-compose.python.yml exec -T leetcode-fastapi curl -f http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ Service is healthy!"
        break
    fi
    sleep 2
    counter=$((counter + 2))
done

if [ $counter -ge $timeout ]; then
    echo "❌ Service failed to become healthy within $timeout seconds"
    docker-compose -f docker-compose.python.yml logs leetcode-fastapi
    exit 1
fi

# Run verification script
echo "🧪 Running production verification..."
docker-compose -f docker-compose.python.yml exec -T leetcode-fastapi python scripts/verify_setup.py

echo "🎉 Production deployment completed successfully!"
echo "📊 Service is running at: http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo "🔍 GraphQL Playground: http://localhost:8000/graphql"

# Show service status
echo "📋 Service status:"
docker-compose -f docker-compose.python.yml ps