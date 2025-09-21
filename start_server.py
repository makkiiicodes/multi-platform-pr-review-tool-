"""
Simple server startup script that avoids Ollama initialization issues
"""

import os
import sys
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_requirements():
    """Check if all requirements are met"""
    logger.info("🔍 Checking requirements...")
    
    # Check GitHub token
    github_token = os.getenv('GITHUB_TOKEN')
    if not github_token:
        logger.error("❌ GITHUB_TOKEN environment variable is not set")
        logger.info("💡 Set it with: $env:GITHUB_TOKEN='your_token_here'")
        return False
    
    logger.info("✅ GitHub token found")
    
    # Check if Ollama is running
    try:
        import requests
        response = requests.get('http://localhost:11434/api/tags', timeout=5)
        if response.status_code == 200:
            logger.info("✅ Ollama is running")
            models = response.json()
            mistral_available = any('mistral' in model['name'] for model in models.get('models', []))
            if mistral_available:
                logger.info("✅ Mistral model is available")
            else:
                logger.warning("⚠️ Mistral model not found. Available models:")
                for model in models.get('models', []):
                    logger.info(f"   - {model['name']}")
        else:
            logger.error("❌ Ollama is not responding")
            return False
    except Exception as e:
        logger.error(f"❌ Cannot connect to Ollama: {e}")
        logger.info("💡 Start Ollama with: ollama serve")
        return False
    
    return True

def start_server():
    """Start the FastAPI server"""
    if not check_requirements():
        logger.error("❌ Requirements check failed. Please fix the issues above.")
        return False
    
    logger.info("🚀 Starting PR Review Tool server...")
    
    try:
        import uvicorn
        from main import app
        
        # Start server
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8001,
            reload=True,
            log_level="info"
        )
        
    except Exception as e:
        logger.error(f"❌ Failed to start server: {e}")
        return False

if __name__ == "__main__":
    start_server()
