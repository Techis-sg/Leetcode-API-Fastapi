#!/bin/bash

# Secrets management script for LeetCode FastAPI
set -e

SECRETS_DIR=".secrets"
ENV_FILE=".env"

# Function to display usage
usage() {
    echo "Usage: $0 {init|add|remove|list|rotate|backup|restore}"
    echo ""
    echo "Commands:"
    echo "  init     - Initialize secrets management"
    echo "  add      - Add a new secret"
    echo "  remove   - Remove a secret"
    echo "  list     - List all secrets (names only)"
    echo "  rotate   - Rotate existing secrets"
    echo "  backup   - Backup secrets to encrypted file"
    echo "  restore  - Restore secrets from backup"
    echo ""
    exit 1
}

# Initialize secrets directory
init_secrets() {
    echo "🔐 Initializing secrets management..."
    
    mkdir -p "$SECRETS_DIR"
    chmod 700 "$SECRETS_DIR"
    
    # Create .gitignore for secrets
    cat > "$SECRETS_DIR/.gitignore" << EOF
# Ignore all secrets
*
!.gitignore
!README.md
EOF

    # Create README
    cat > "$SECRETS_DIR/README.md" << EOF
# Secrets Directory

This directory contains sensitive configuration files and secrets.

**IMPORTANT**: Never commit actual secret files to version control.

## Files:
- \`.env.production\` - Production environment variables
- \`.env.staging\` - Staging environment variables  
- \`ssl/\` - SSL certificates and keys
- \`api_keys/\` - API keys and tokens

## Usage:
Use the \`manage_secrets.sh\` script to manage secrets safely.
EOF

    echo "✅ Secrets management initialized"
    echo "📁 Secrets directory: $SECRETS_DIR"
}

# Add a new secret
add_secret() {
    local secret_name="$1"
    local secret_value="$2"
    
    if [ -z "$secret_name" ]; then
        read -p "Secret name: " secret_name
    fi
    
    if [ -z "$secret_value" ]; then
        read -s -p "Secret value: " secret_value
        echo
    fi
    
    if [ -z "$secret_name" ] || [ -z "$secret_value" ]; then
        echo "❌ Secret name and value are required"
        exit 1
    fi
    
    # Store secret in file
    echo "$secret_value" > "$SECRETS_DIR/$secret_name"
    chmod 600 "$SECRETS_DIR/$secret_name"
    
    echo "✅ Secret '$secret_name' added"
}

# Remove a secret
remove_secret() {
    local secret_name="$1"
    
    if [ -z "$secret_name" ]; then
        read -p "Secret name to remove: " secret_name
    fi
    
    if [ ! -f "$SECRETS_DIR/$secret_name" ]; then
        echo "❌ Secret '$secret_name' not found"
        exit 1
    fi
    
    # Securely delete the file
    shred -vfz -n 3 "$SECRETS_DIR/$secret_name" 2>/dev/null || rm -f "$SECRETS_DIR/$secret_name"
    
    echo "✅ Secret '$secret_name' removed"
}

# List all secrets
list_secrets() {
    echo "🔐 Available secrets:"
    
    if [ ! -d "$SECRETS_DIR" ]; then
        echo "❌ Secrets directory not found. Run 'init' first."
        exit 1
    fi
    
    for file in "$SECRETS_DIR"/*; do
        if [ -f "$file" ] && [ "$(basename "$file")" != ".gitignore" ] && [ "$(basename "$file")" != "README.md" ]; then
            echo "  - $(basename "$file")"
        fi
    done
}

# Generate production environment file
generate_production_env() {
    echo "🏭 Generating production environment file..."
    
    cat > "$SECRETS_DIR/.env.production" << EOF
# Production Environment Configuration
# Generated on $(date)

# API Configuration
DEBUG=false
API_TITLE="LeetCode API"
API_VERSION="2.0.0"

# Feature Toggles
ENABLE_CACHING=true
ENABLE_RATE_LIMITING=true
ENABLE_GRAPHQL=true

# Cache Settings
CACHE_TTL=300
CACHE_BACKEND=redis
REDIS_URL=redis://redis:6379/0

# Rate Limiting
RATE_LIMIT_REQUESTS=120
RATE_LIMIT_WINDOW=3600

# LeetCode API
LEETCODE_GRAPHQL_URL=https://leetcode.com/graphql
LEETCODE_REFERER=https://leetcode.com

# Security
SECRET_KEY=$(openssl rand -hex 32)
ALLOWED_HOSTS=["localhost", "your-domain.com"]
CORS_ORIGINS=["https://your-frontend.com"]

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# Database (if needed in future)
# DATABASE_URL=postgresql://user:password@db:5432/leetcode_api

# Monitoring (if needed)
# SENTRY_DSN=your-sentry-dsn
# PROMETHEUS_ENABLED=true
EOF

    chmod 600 "$SECRETS_DIR/.env.production"
    echo "✅ Production environment file created: $SECRETS_DIR/.env.production"
}

# Backup secrets
backup_secrets() {
    local backup_file="secrets_backup_$(date +%Y%m%d_%H%M%S).tar.gz.gpg"
    
    echo "💾 Creating encrypted backup..."
    
    # Create encrypted backup
    tar -czf - "$SECRETS_DIR" | gpg --symmetric --cipher-algo AES256 --output "$backup_file"
    
    echo "✅ Encrypted backup created: $backup_file"
    echo "⚠️  Store this backup file securely and remember the passphrase!"
}

# Restore secrets
restore_secrets() {
    local backup_file="$1"
    
    if [ -z "$backup_file" ]; then
        read -p "Backup file path: " backup_file
    fi
    
    if [ ! -f "$backup_file" ]; then
        echo "❌ Backup file not found: $backup_file"
        exit 1
    fi
    
    echo "🔄 Restoring secrets from backup..."
    
    # Decrypt and extract
    gpg --decrypt "$backup_file" | tar -xzf -
    
    echo "✅ Secrets restored from backup"
}

# Main script logic
case "${1:-}" in
    init)
        init_secrets
        generate_production_env
        ;;
    add)
        add_secret "$2" "$3"
        ;;
    remove)
        remove_secret "$2"
        ;;
    list)
        list_secrets
        ;;
    rotate)
        echo "🔄 Secret rotation not implemented yet"
        ;;
    backup)
        backup_secrets
        ;;
    restore)
        restore_secrets "$2"
        ;;
    *)
        usage
        ;;
esac