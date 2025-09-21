"""
FastAPI Main Application for GitHub Pull Request Review Tool

This module provides a REST API interface for reviewing GitHub Pull Requests
using a local Ollama LLM model.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from typing import Optional
import logging
import os
from backend import review_pr_multi_platform, review_github_pr, review_gitlab_mr, review_bitbucket_pr
from git_adapters import GitServerType

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Multi-Platform PR Review Tool",
    description="A comprehensive tool to review Pull Requests from GitHub, GitLab, and Bitbucket using Ollama LLM with advanced code analysis",
    version="2.0.0"
)


@app.get("/")
async def root():
    """
    Root endpoint providing API information.
    
    Returns:
        Dictionary with API information
    """
    return {
        "message": "Multi-Platform Pull Request Review Tool",
        "version": "2.0.0",
        "supported_platforms": ["github", "gitlab", "bitbucket"],
        "features": [
            "Multi-platform support",
            "Comprehensive code quality analysis",
            "AI-powered feedback with Ollama",
            "Inline review comments",
            "Quality scoring system",
            "Security vulnerability detection",
            "Performance analysis",
            "Maintainability assessment"
        ],
        "endpoints": {
            "review_pr": "/review_pr?server_type=<platform>&owner=<owner>&repo=<repo>&pr_number=<number>",
            "review_github": "/review_github?owner=<owner>&repo=<repo>&pr_number=<number>",
            "review_gitlab": "/review_gitlab?owner=<owner>&repo=<repo>&mr_number=<number>",
            "review_bitbucket": "/review_bitbucket?owner=<owner>&repo=<repo>&pr_number=<number>",
            "health": "/health",
            "models": "/models"
        }
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint to verify the service is running.
    
    Returns:
        Dictionary with health status
    """
    return {"status": "healthy", "service": "github-pr-reviewer"}


@app.get("/review_pr")
async def review_pr_endpoint(
    server_type: str = Query(..., description="Git server type (github, gitlab, bitbucket)"),
    owner: str = Query(..., description="Repository owner (username or organization)"),
    repo: str = Query(..., description="Repository name"),
    pr_number: int = Query(..., description="Pull Request/Merge Request number", gt=0)
):
    """
    Review a Pull Request/Merge Request from any supported git platform.
    
    Args:
        server_type: Git server type (github, gitlab, bitbucket)
        owner: Repository owner (username or organization)
        repo: Repository name
        pr_number: Pull Request/Merge Request number (must be positive integer)
        
    Returns:
        JSON response containing comprehensive PR review information
        
    Raises:
        HTTPException: For various error conditions
    """
    try:
        logger.info(f"Review request received for {server_type}/{owner}/{repo}#{pr_number}")
        
        # Validate server type
        try:
            GitServerType(server_type.lower())
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported server type: {server_type}. Supported types: github, gitlab, bitbucket"
            )
        
        # Get token for the specified server type
        token_env_vars = {
            'github': 'GITHUB_TOKEN',
            'gitlab': 'GITLAB_TOKEN',
            'bitbucket': 'BITBUCKET_TOKEN'
        }
        
        token_env = token_env_vars.get(server_type.lower())
        token = os.getenv(token_env)
        
        if not token:
            logger.error(f"{token_env} environment variable is not set")
            raise HTTPException(
                status_code=500,
                detail=f"{server_type.title()} token not configured. Please set {token_env} environment variable."
            )
        
        # Get optional LLM model from environment
        llm_model = os.getenv('LLM_MODEL_NAME', 'mistral')
        
        # Perform the comprehensive PR review
        review_result = review_pr_multi_platform(
            server_type=server_type.lower(),
            owner=owner,
            repo=repo,
            pr_number=pr_number,
            token=token,
            llm_model=llm_model
        )
        
        logger.info(f"Successfully completed review for {server_type}/{owner}/{repo}#{pr_number}")
        return JSONResponse(content=review_result)
        
    except HTTPException:
        raise
    except ValueError as e:
        # Handle PR not found or invalid input
        logger.warning(f"Validation error for {server_type}/{owner}/{repo}#{pr_number}: {e}")
        raise HTTPException(status_code=404, detail=str(e))
        
    except Exception as e:
        # Handle all other errors (API failures, LLM errors, etc.)
        logger.error(f"Error reviewing {server_type}/{owner}/{repo}#{pr_number}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/review_github")
async def review_github_endpoint(
    owner: str = Query(..., description="GitHub repository owner (username or organization)"),
    repo: str = Query(..., description="Repository name"),
    pr_number: int = Query(..., description="Pull Request number", gt=0)
):
    """
    Review a GitHub Pull Request (convenience endpoint).
    
    Args:
        owner: GitHub repository owner
        repo: Repository name
        pr_number: Pull Request number
        
    Returns:
        JSON response containing comprehensive PR review information
        
    Raises:
        HTTPException: For various error conditions
    """
    try:
        logger.info(f"GitHub review request received for {owner}/{repo}#{pr_number}")
        
        # Validate environment variables
        github_token = os.getenv('GITHUB_TOKEN')
        if not github_token:
            logger.error("GITHUB_TOKEN environment variable is not set")
            raise HTTPException(
                status_code=500,
                detail="GitHub token not configured. Please set GITHUB_TOKEN environment variable."
            )
        
        # Get optional LLM model from environment
        llm_model = os.getenv('LLM_MODEL_NAME', 'mistral')
        
        # Perform the comprehensive PR review
        review_result = review_github_pr(
            owner=owner,
            repo=repo,
            pr_number=pr_number,
            github_token=github_token,
            llm_model=llm_model
        )
        
        logger.info(f"Successfully completed GitHub review for {owner}/{repo}#{pr_number}")
        return JSONResponse(content=review_result)
        
    except ValueError as e:
        logger.warning(f"Validation error for GitHub {owner}/{repo}#{pr_number}: {e}")
        raise HTTPException(status_code=404, detail=str(e))
        
    except Exception as e:
        logger.error(f"Error reviewing GitHub {owner}/{repo}#{pr_number}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/review_gitlab")
async def review_gitlab_endpoint(
    owner: str = Query(..., description="GitLab project owner/group"),
    repo: str = Query(..., description="Repository name"),
    mr_number: int = Query(..., description="Merge Request number", gt=0)
):
    """
    Review a GitLab Merge Request.
    
    Args:
        owner: GitLab project owner/group
        repo: Repository name
        mr_number: Merge Request number
        
    Returns:
        JSON response containing comprehensive MR review information
        
    Raises:
        HTTPException: For various error conditions
    """
    try:
        logger.info(f"GitLab review request received for {owner}/{repo}#{mr_number}")
        
        # Validate environment variables
        gitlab_token = os.getenv('GITLAB_TOKEN')
        if not gitlab_token:
            logger.error("GITLAB_TOKEN environment variable is not set")
            raise HTTPException(
                status_code=500,
                detail="GitLab token not configured. Please set GITLAB_TOKEN environment variable."
            )
        
        # Get optional LLM model from environment
        llm_model = os.getenv('LLM_MODEL_NAME', 'mistral')
        
        # Perform the comprehensive MR review
        review_result = review_gitlab_mr(
            owner=owner,
            repo=repo,
            mr_number=mr_number,
            gitlab_token=gitlab_token,
            llm_model=llm_model
        )
        
        logger.info(f"Successfully completed GitLab review for {owner}/{repo}#{mr_number}")
        return JSONResponse(content=review_result)
        
    except ValueError as e:
        logger.warning(f"Validation error for GitLab {owner}/{repo}#{mr_number}: {e}")
        raise HTTPException(status_code=404, detail=str(e))
        
    except Exception as e:
        logger.error(f"Error reviewing GitLab {owner}/{repo}#{mr_number}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/review_bitbucket")
async def review_bitbucket_endpoint(
    owner: str = Query(..., description="Bitbucket repository owner"),
    repo: str = Query(..., description="Repository name"),
    pr_number: int = Query(..., description="Pull Request number", gt=0)
):
    """
    Review a Bitbucket Pull Request.
    
    Args:
        owner: Bitbucket repository owner
        repo: Repository name
        pr_number: Pull Request number
        
    Returns:
        JSON response containing comprehensive PR review information
        
    Raises:
        HTTPException: For various error conditions
    """
    try:
        logger.info(f"Bitbucket review request received for {owner}/{repo}#{pr_number}")
        
        # Validate environment variables
        bitbucket_token = os.getenv('BITBUCKET_TOKEN')
        if not bitbucket_token:
            logger.error("BITBUCKET_TOKEN environment variable is not set")
            raise HTTPException(
                status_code=500,
                detail="Bitbucket token not configured. Please set BITBUCKET_TOKEN environment variable."
            )
        
        # Get optional LLM model from environment
        llm_model = os.getenv('LLM_MODEL_NAME', 'mistral')
        
        # Perform the comprehensive PR review
        review_result = review_bitbucket_pr(
            owner=owner,
            repo=repo,
            pr_number=pr_number,
            bitbucket_token=bitbucket_token,
            llm_model=llm_model
        )
        
        logger.info(f"Successfully completed Bitbucket review for {owner}/{repo}#{pr_number}")
        return JSONResponse(content=review_result)
        
    except ValueError as e:
        logger.warning(f"Validation error for Bitbucket {owner}/{repo}#{pr_number}: {e}")
        raise HTTPException(status_code=404, detail=str(e))
        
    except Exception as e:
        logger.error(f"Error reviewing Bitbucket {owner}/{repo}#{pr_number}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/models")
async def list_available_models():
    """
    List available Ollama models (if Ollama is accessible).
    
    Returns:
        JSON response with available models or error message
    """
    try:
        import ollama
        
        # Try to list available models
        models = ollama.list()
        model_names = [model['name'] for model in models['models']]
        
        return {
            "available_models": model_names,
            "current_model": os.getenv('LLM_MODEL_NAME', 'mistral')
        }
        
    except Exception as e:
        logger.error(f"Failed to list Ollama models: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "error": "Failed to list Ollama models",
                "detail": str(e),
                "current_model": os.getenv('LLM_MODEL_NAME', 'mistral')
            }
        )


if __name__ == "__main__":
    import uvicorn
    
    # Get configuration from environment variables
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 8001))
    reload = os.getenv('RELOAD', 'true').lower() == 'true'
    
    logger.info(f"Starting GitHub PR Review Tool on {host}:{port}")
    logger.info(f"Reload mode: {reload}")
    
    # Run the FastAPI application
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )
