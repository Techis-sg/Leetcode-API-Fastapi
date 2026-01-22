#!/usr/bin/env python3
"""
Script to verify that the project setup is working correctly.
"""
import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    # Test imports
    from app.core.settings import settings
    from app.main import app
    
    print("✅ All imports successful")
    
    # Test settings
    assert settings.API_TITLE == "LeetCode API"
    assert settings.API_VERSION == "2.0.0"
    print("✅ Settings configuration working")
    
    # Test FastAPI app
    assert app.title == settings.API_TITLE
    assert app.version == settings.API_VERSION
    print("✅ FastAPI app configuration working")
    
    print("\n🎉 Project setup verification completed successfully!")
    print(f"API Title: {settings.API_TITLE}")
    print(f"API Version: {settings.API_VERSION}")
    print(f"Debug Mode: {settings.DEBUG}")
    print(f"Caching Enabled: {settings.ENABLE_CACHING}")
    print(f"Rate Limiting Enabled: {settings.ENABLE_RATE_LIMITING}")
    print(f"GraphQL Enabled: {settings.ENABLE_GRAPHQL}")
    
except Exception as e:
    print(f"❌ Setup verification failed: {e}")
    sys.exit(1)