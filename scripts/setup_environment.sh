#!/bin/bash

# Environment setup script for LeetCode FastAPI
set -e

echo "🔧 Setting up environment for LeetCode FastAPI..."

# Function to prompt for input with default value
prompt_with_default() {
    local prompt="$1"
    local default="$2"
    local var_name="$3"
    
    read -p "$prompt [$default]: " input
    if [ -z "$input" ]; then
        input="$default"
    fi
    eval "$var_name='$input'"
}

# Function to prompt for yes/no with default
prompt_yes_no() {
    local prompt="$1"
    local default="$2"
    local var_name="$3"
    
    while true; do
        read -p "$prompt (y/n) [$default]: " yn
        if [ -z "$yn" ]; then
            yn="$default"
        fi
        case $yn in
            [Yy]* ) eval "$var_name=true"; break;;
            [Nn]* ) eval "$var_name=false"; break;;
            * ) echo "Please answer yes or no.";;
        esac
    done
}

echo "📝 Configuring environment variables..."

# API Configuration
prompt_with_default "API Title" "LeetCode API" API_TITLE
prompt_with_default "API Version" "2.0.0" API_VERSION
prompt_yes_no "Enable Debug Mode" "n" DEBUG

# Feature Toggles
prompt_yes_no "Enable Caching" "y" ENABLE_CACHING
prompt_yes_no "Enable Rate Limiting" "y" ENABLE_RATE_LIMITING
prompt_yes_no "Enable GraphQL" "y" ENABLE_GRAPHQL

# Cache Settings
if [ "$ENABLE_CACHING" = "true" ]; then
    prompt_with_default "Cache TTL (seconds)" "300" CACHE_TTL
    prompt_with_default "Cache Backend" "memory" CACHE_BACKEND
fi

# Rate Limiting
if [ "$ENABLE_RATE_LIMITING" = "true" ]; then
    prompt_with_default "Rate Limit Requests per Hour" "120" RATE_LIMIT_REQUESTS
    prompt_with_default "Rate Limit Window (seconds)" "3600" RATE_LIMIT_WINDOW
fi

# LeetCode API Configuration
prompt_with_default "LeetCode GraphQL URL" "https://leetcode.com/graphql" LEETCODE_GRAPHQL_URL
prompt_with_default "LeetCode Referer" "https://leetcode.com" LEETCODE_REFERER

# Create .env file
echo "📄 Creating .env file..."
cat > .env << EOF
# Environment configuration for LeetCode FastAPI
# Generated on $(date)

# API Configuration
DEBUG=$DEBUG
API_TITLE="$API_TITLE"
API_VERSION="$API_VERSION"

# Feature Toggles
ENABLE_CACHING=$ENABLE_CACHING
ENABLE_RATE_LIMITING=$ENABLE_RATE_LIMITING
ENABLE_GRAPHQL=$ENABLE_GRAPHQL

# Cache Settings
CACHE_TTL=${CACHE_TTL:-300}
CACHE_BACKEND="${CACHE_BACKEND:-memory}"

# Rate Limiting
RATE_LIMIT_REQUESTS=${RATE_LIMIT_REQUESTS:-120}
RATE_LIMIT_WINDOW=${RATE_LIMIT_WINDOW:-3600}

# LeetCode API
LEETCODE_GRAPHQL_URL="$LEETCODE_GRAPHQL_URL"
LEETCODE_REFERER="$LEETCODE_REFERER"

# Additional settings (uncomment and modify as needed)
# LOG_LEVEL=INFO
# CORS_ORIGINS=["http://localhost:3000", "http://localhost:8080"]
# MAX_REQUEST_SIZE=16777216
# TIMEOUT_SECONDS=30
EOF

echo "✅ Environment configuration completed!"
echo "📄 Configuration saved to .env"

# Validate the configuration
echo "🧪 Validating configuration..."
if python3 -c "
import os
from pathlib import Path
import sys

# Add app to path
sys.path.insert(0, str(Path.cwd()))

# Load environment
from dotenv import load_dotenv
load_dotenv()

# Test settings import
try:
    from app.core.settings import settings
    print('✅ Settings loaded successfully')
    print(f'   API Title: {settings.API_TITLE}')
    print(f'   Debug Mode: {settings.DEBUG}')
    print(f'   Caching: {settings.ENABLE_CACHING}')
    print(f'   Rate Limiting: {settings.ENABLE_RATE_LIMITING}')
    print(f'   GraphQL: {settings.ENABLE_GRAPHQL}')
except Exception as e:
    print(f'❌ Configuration validation failed: {e}')
    sys.exit(1)
" 2>/dev/null; then
    echo "🎉 Environment setup completed successfully!"
else
    echo "⚠️  Configuration created but validation failed. Please check your Python environment."
fi

echo ""
echo "Next steps:"
echo "1. Review the .env file and adjust settings as needed"
echo "2. Run './scripts/deploy_development.sh' for development"
echo "3. Run './scripts/deploy_production.sh' for production"