@echo off
REM Development deployment script for LeetCode FastAPI (Windows)
setlocal enabledelayedexpansion

echo 🛠️  Starting development deployment...

REM Check if .env file exists, create if not
if not exist ".env" (
    echo ⚠️  .env file not found. Creating from .env.example...
    copy .env.example .env
    REM Set development-friendly defaults using PowerShell
    powershell -Command "(Get-Content .env) -replace 'DEBUG=false', 'DEBUG=true' -replace 'ENABLE_CACHING=true', 'ENABLE_CACHING=false' -replace 'ENABLE_RATE_LIMITING=true', 'ENABLE_RATE_LIMITING=false' | Set-Content .env"
    echo ✅ Created .env with development defaults
)

REM Build development image
echo 🏗️  Building development Docker image...
docker-compose -f docker-compose.python.yml build --no-cache leetcode-fastapi-dev

REM Stop existing containers
echo 🔄 Stopping existing containers...
docker-compose -f docker-compose.python.yml --profile dev down

REM Start development services
echo 🚀 Starting development services...
docker-compose -f docker-compose.python.yml --profile dev up -d

REM Wait for services to be ready
echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak >nul

REM Check if FastAPI service is healthy
powershell -Command "& {for($i=0; $i -lt 15; $i++) { try { Invoke-RestMethod -Uri 'http://localhost:8001/health' -TimeoutSec 2; Write-Host '✅ FastAPI service is healthy!'; exit 0 } catch { Start-Sleep 2 } } Write-Host '❌ FastAPI service failed to become healthy'; exit 1 }"

if errorlevel 1 (
    echo ❌ FastAPI service health check failed
    docker-compose -f docker-compose.python.yml --profile dev logs leetcode-fastapi-dev
    exit /b 1
)

echo 🎉 Development deployment completed successfully!
echo 📊 Development server: http://localhost:8001
echo 📚 API Documentation: http://localhost:8001/docs
echo 🔍 GraphQL Playground: http://localhost:8001/graphql
echo 🔄 Hot reload is enabled - changes will be reflected automatically

REM Show service status
echo 📋 Service status:
docker-compose -f docker-compose.python.yml --profile dev ps

REM Show logs
echo 📝 Recent logs:
docker-compose -f docker-compose.python.yml --profile dev logs --tail=20 leetcode-fastapi-dev