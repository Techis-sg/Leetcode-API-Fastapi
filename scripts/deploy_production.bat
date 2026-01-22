@echo off
REM Production deployment script for LeetCode FastAPI (Windows)
setlocal enabledelayedexpansion

echo 🚀 Starting production deployment...

REM Check if .env file exists
if not exist ".env" (
    echo ⚠️  .env file not found. Creating from .env.example...
    copy .env.example .env
    echo 📝 Please edit .env file with your production settings before continuing.
    exit /b 1
)

echo 🔍 Validating environment configuration...
REM Basic validation - check if file exists and is not empty
for %%A in (.env) do if %%~zA==0 (
    echo ❌ .env file is empty
    exit /b 1
)

echo ✅ Environment validation passed

REM Build and start production services
echo 🏗️  Building production Docker images...
docker-compose -f docker-compose.python.yml build --no-cache leetcode-fastapi

echo 🔄 Stopping existing containers...
docker-compose -f docker-compose.python.yml down

echo 🚀 Starting production services...
docker-compose -f docker-compose.python.yml up -d leetcode-fastapi

REM Wait for service to be healthy
echo ⏳ Waiting for service to be healthy...
timeout /t 10 /nobreak >nul

REM Check health endpoint
powershell -Command "& {for($i=0; $i -lt 30; $i++) { try { Invoke-RestMethod -Uri 'http://localhost:8000/health' -TimeoutSec 2; Write-Host '✅ Service is healthy!'; exit 0 } catch { Start-Sleep 2 } } Write-Host '❌ Service failed to become healthy'; exit 1 }"

if errorlevel 1 (
    echo ❌ Service health check failed
    docker-compose -f docker-compose.python.yml logs leetcode-fastapi
    exit /b 1
)

echo 🎉 Production deployment completed successfully!
echo 📊 Service is running at: http://localhost:8000
echo 📚 API Documentation: http://localhost:8000/docs
echo 🔍 GraphQL Playground: http://localhost:8000/graphql

REM Show service status
echo 📋 Service status:
docker-compose -f docker-compose.python.yml ps