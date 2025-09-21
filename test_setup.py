"""
Test script to verify the PR review tool setup
"""

import os
import sys

def test_imports():
    """Test all imports"""
    print("🔍 Testing imports...")
    
    try:
        import requests
        print("✅ requests imported successfully")
    except ImportError as e:
        print(f"❌ requests import failed: {e}")
        return False
    
    try:
        import fastapi
        print("✅ fastapi imported successfully")
    except ImportError as e:
        print(f"❌ fastapi import failed: {e}")
        return False
    
    try:
        import uvicorn
        print("✅ uvicorn imported successfully")
    except ImportError as e:
        print(f"❌ uvicorn import failed: {e}")
        return False
    
    try:
        import ollama
        print("✅ ollama imported successfully")
    except ImportError as e:
        print(f"❌ ollama import failed: {e}")
        return False
    
    try:
        from backend import review_pr_multi_platform
        print("✅ backend imported successfully")
    except ImportError as e:
        print(f"❌ backend import failed: {e}")
        return False
    
    try:
        from git_adapters import GitServerType
        print("✅ git_adapters imported successfully")
    except ImportError as e:
        print(f"❌ git_adapters import failed: {e}")
        return False
    
    return True

def test_ollama_connection():
    """Test Ollama connection"""
    print("\n🤖 Testing Ollama connection...")
    
    try:
        import ollama
        models = ollama.list()
        print(f"✅ Ollama connected successfully")
        print(f"📋 Available models: {[model['name'] for model in models['models']]}")
        
        # Check if mistral is available
        mistral_available = any('mistral' in model['name'] for model in models['models'])
        if mistral_available:
            print("✅ Mistral model is available")
        else:
            print("⚠️ Mistral model not found. Available models:")
            for model in models['models']:
                print(f"   - {model['name']}")
        
        return mistral_available
        
    except Exception as e:
        print(f"❌ Ollama connection failed: {e}")
        print("💡 Make sure Ollama is running: ollama serve")
        return False

def test_github_token():
    """Test GitHub token"""
    print("\n🔑 Testing GitHub token...")
    
    token = os.getenv('GITHUB_TOKEN')
    if token:
        print("✅ GITHUB_TOKEN environment variable is set")
        print(f"🔍 Token starts with: {token[:10]}...")
        return True
    else:
        print("❌ GITHUB_TOKEN environment variable is not set")
        print("💡 Set it with: $env:GITHUB_TOKEN='your_token_here'")
        return False

def main():
    """Main test function"""
    print("🚀 PR Review Tool Setup Test")
    print("=" * 50)
    
    # Test imports
    imports_ok = test_imports()
    
    # Test Ollama
    ollama_ok = test_ollama_connection()
    
    # Test GitHub token
    token_ok = test_github_token()
    
    print("\n📊 Test Results:")
    print("=" * 50)
    print(f"Imports: {'✅ PASS' if imports_ok else '❌ FAIL'}")
    print(f"Ollama: {'✅ PASS' if ollama_ok else '❌ FAIL'}")
    print(f"GitHub Token: {'✅ PASS' if token_ok else '❌ FAIL'}")
    
    if imports_ok and ollama_ok and token_ok:
        print("\n🎉 All tests passed! You're ready to run the tool.")
        return True
    else:
        print("\n⚠️ Some tests failed. Please fix the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
