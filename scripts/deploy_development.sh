#!/bin/bash

# Development deployment script for LeetCode FastAPI
set -e

echo "🛠️  Starting development deployment..."

# Check if .env file exists, create if not
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    # Set development-friendly defaults
    sed -i 's/DEBUG=false/DEBUG=true/' .env
    sed -i 's/ENABLE_CACHING=true/ENABLE_CACHING=false/' .env
    sed -i 's/ENABLE_RATE_LIMITING=true/ENABLE_RATE_LIMITING=false/' .env
    echo "✅ Created .env with development defaults"
fi

# Build development image
echo "🏗️  Building development Docker image..."
docker-compose -f docker-compose.python.yml build --no-cache leetcode-fastapi-dev

# Stop existing containers
echo "🔄 Stopping existing containers..."
docker-compose -f docker-compose.python.yml --profile dev down

# Start development services with Redis
echo "🚀 Starting development services..."
docker-compose -f docker-compose.python.yml --profile dev up -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if FastAPI service is healthy
timeout=30
counter=0
while [ $counter -lt $timeout ]; do
    if curl -f http://localhost:8001/health > /dev/null 2>&1; then
        echo "✅ FastAPI service is healthy!"
        break
    fi
    sleep 2
    counter=$((counter + 2))
done

if [ $counter -ge $timeout ]; then
    echo "❌ FastAPI service failed to become healthy"
    docker-compose -f docker-compose.python.yml --profile dev logs leetcode-fastapi-dev
    exit 1
fi

# Check Redis if running
if docker-compose -f docker-compose.python.yml --profile dev ps redis | grep -q "Up"; then
    echo "✅ Redis service is running"
fi

echo "🎉 Development deployment completed successfully!"
echo "📊 Development server: http://localhost:8001"
echo "📚 API Documentation: http://localhost:8001/docs"
echo "🔍 GraphQL Playground: http://localhost:8001/graphql"
echo "🔄 Hot reload is enabled - changes will be reflected automatically"

# Show service status
echo "📋 Service status:"
docker-compose -f docker-compose.python.yml --profile dev ps

# Show logs
echo "📝 Recent logs:"
docker-compose -f docker-compose.python.yml --profile dev logs --tail=20 leetcode-fastapi-dev