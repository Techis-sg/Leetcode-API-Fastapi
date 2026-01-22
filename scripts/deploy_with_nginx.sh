#!/bin/bash

# Production deployment with Nginx reverse proxy
set -e

echo "🌐 Starting production deployment with Nginx..."

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "📝 Please edit .env file with your production settings before continuing."
    exit 1
fi

# Create SSL directory if it doesn't exist
mkdir -p nginx/ssl

# Check if SSL certificates exist
if [ ! -f "nginx/ssl/cert.pem" ] || [ ! -f "nginx/ssl/key.pem" ]; then
    echo "⚠️  SSL certificates not found. Generating self-signed certificates for development..."
    openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
        -keyout nginx/ssl/key.pem \
        -out nginx/ssl/cert.pem \
        -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"
    echo "✅ Self-signed certificates generated"
fi

# Build and start all services
echo "🏗️  Building Docker images..."
docker-compose -f docker-compose.python.yml build --no-cache

echo "🔄 Stopping existing containers..."
docker-compose -f docker-compose.python.yml --profile nginx down

echo "🚀 Starting production services with Nginx..."
docker-compose -f docker-compose.python.yml --profile nginx up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
sleep 15

# Check FastAPI service health
timeout=60
counter=0
while [ $counter -lt $timeout ]; do
    if docker-compose -f docker-compose.python.yml exec -T leetcode-fastapi curl -f http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ FastAPI service is healthy!"
        break
    fi
    sleep 2
    counter=$((counter + 2))
done

if [ $counter -ge $timeout ]; then
    echo "❌ FastAPI service failed to become healthy"
    docker-compose -f docker-compose.python.yml --profile nginx logs leetcode-fastapi
    exit 1
fi

# Check Nginx service
if curl -f http://localhost/health > /dev/null 2>&1; then
    echo "✅ Nginx reverse proxy is working!"
else
    echo "❌ Nginx reverse proxy is not responding"
    docker-compose -f docker-compose.python.yml --profile nginx logs nginx
    exit 1
fi

echo "🎉 Production deployment with Nginx completed successfully!"
echo "🌐 Service is available at: http://localhost"
echo "🔒 HTTPS available at: https://localhost (self-signed cert)"
echo "📚 API Documentation: http://localhost/docs"
echo "🔍 GraphQL Playground: http://localhost/graphql"

# Show service status
echo "📋 Service status:"
docker-compose -f docker-compose.python.yml --profile nginx ps

# Show recent logs
echo "📝 Recent logs:"
docker-compose -f docker-compose.python.yml --profile nginx logs --tail=10