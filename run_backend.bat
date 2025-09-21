@echo off
echo Starting GitHub PR Review Tool Backend...
echo.
echo Make sure you have:
echo 1. Ollama installed and running
echo 2. Mistral model pulled (run: ollama pull mistral)
echo 3. GITHUB_TOKEN environment variable set
echo.

REM Check if GITHUB_TOKEN is set
if "%GITHUB_TOKEN%"=="" (
    echo ERROR: GITHUB_TOKEN environment variable is not set!
    echo Please set it with: set GITHUB_TOKEN=your_token_here
    echo.
    pause
    exit /b 1
)

echo Starting server on http://localhost:8001
echo Press Ctrl+C to stop the server
echo.

python main.py

pause
