# Multi-Platform Pull Request Review Tool

A comprehensive Python backend service that integrates with multiple git platforms (GitHub, GitLab, Bitbucket) and Ollama's Mistral model to provide automated Pull Request reviews with advanced code quality analysis, scoring, and CI/CD integration.

## Features

### 🎯 Core Features
- **Multi-Platform Support**: GitHub, GitLab, and Bitbucket integration
- **Advanced Code Analysis**: Structure, readability, security, performance, and maintainability analysis
- **Quality Scoring System**: Comprehensive 0-100 scoring with detailed breakdowns
- **AI-Powered Reviews**: Enhanced LLM feedback using Ollama Mistral model
- **Inline Review Comments**: Generate platform-specific review comments
- **Issue Detection**: Automated detection of bugs, security vulnerabilities, and code smells

### 🚀 Advanced Features
- **CI/CD Integration**: GitHub Actions, GitLab CI, Jenkins, and Azure DevOps support
- **Quality Gates**: Configurable quality thresholds and automated blocking
- **Modular Architecture**: Extensible design with separate adapters for each platform
- **Configuration Management**: YAML/JSON configuration with environment variable support
- **Comprehensive Logging**: Detailed logging and error handling
- **RESTful API**: FastAPI with automatic documentation and multiple endpoints

### 📊 Analysis Capabilities
- **Code Structure**: Import organization, naming conventions, line length analysis
- **Security Analysis**: SQL injection, XSS, path traversal, hardcoded secrets detection
- **Performance Analysis**: Nested loops, inefficient string operations, memory leaks
- **Maintainability**: Function length, TODO comments, complexity metrics
- **Readability**: Magic numbers, hardcoded strings, documentation quality

## Prerequisites

1. **Python 3.12+**
2. **Ollama installed and running** with Mistral model
3. **GitHub Personal Access Token** with appropriate permissions

### Installing Ollama and Mistral

```bash
# Install Ollama (visit https://ollama.ai for installation instructions)
# Then pull the Mistral model
ollama pull mistral
```

### GitHub Token Setup

1. Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate a new token with these permissions:
   - `repo` (for private repositories)
   - `public_repo` (for public repositories)
   - `read:org` (if reviewing organization repositories)

## Installation

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set environment variables**:
   ```bash
   # Required
   export GITHUB_TOKEN="your_github_token_here"
   
   # Optional (defaults to 'mistral')
   export LLM_MODEL_NAME="mistral"
   
   # Optional (defaults to port 8001)
   export PORT=8001
   
   # Optional (defaults to true for development)
   export RELOAD=true
   ```

## Usage

### Starting the Server

```bash
# Run with uvicorn (recommended for development)
python main.py

# Or run directly with uvicorn
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

The server will start on `http://localhost:8001`

### API Endpoints

#### 1. Review Pull Request (Query Parameters)
```bash
GET /review_pr?owner=<owner>&repo=<repo>&pr_number=<number>
```

**Example**:
```bash
curl "http://localhost:8001/review_pr?owner=microsoft&repo=vscode&pr_number=12345"
```

#### 2. Review Pull Request (Path Parameters)
```bash
GET /review_pr/{owner}/{repo}/{pr_number}
```

**Example**:
```bash
curl "http://localhost:8001/review_pr/microsoft/vscode/12345"
```

#### 3. Health Check
```bash
GET /health
```

#### 4. List Available Models
```bash
GET /models
```

#### 5. API Documentation
- **Swagger UI**: `http://localhost:8001/docs`
- **ReDoc**: `http://localhost:8001/redoc`

### Response Format

```json
{
  "pr_number": 12345,
  "title": "Fix authentication bug in login flow",
  "author": "developer123",
  "url": "https://github.com/owner/repo/pull/12345",
  "files_changed": [
    "src/auth/login.py",
    "tests/test_auth.py"
  ],
  "llm_feedback": "## Code Review Summary\n\n### Positive Aspects\n- Good error handling in the login function\n- Comprehensive test coverage\n\n### Areas for Improvement\n- Consider adding input validation\n- The password hashing could be more secure\n\n### Security Concerns\n- No rate limiting on login attempts\n- Consider implementing 2FA\n\n### Overall Assessment\nThis is a solid improvement to the authentication system. The code is well-structured and the tests are comprehensive. Consider addressing the security concerns before merging.",
  "state": "open",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T14:45:00Z"
}
```

## Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GITHUB_TOKEN` | Yes | - | GitHub Personal Access Token |
| `LLM_MODEL_NAME` | No | `mistral` | Ollama model name to use |
| `PORT` | No | `8001` | Server port |
| `HOST` | No | `0.0.0.0` | Server host |
| `RELOAD` | No | `true` | Enable auto-reload for development |

### Ollama Model Configuration

The tool uses Ollama's chat interface. You can use any compatible model:

```bash
# Pull different models
ollama pull mistral
ollama pull codellama
ollama pull llama2

# Set the model via environment variable
export LLM_MODEL_NAME="codellama"
```

## Error Handling

The API returns appropriate HTTP status codes:

- **200**: Success
- **404**: Pull Request not found
- **500**: Internal server error (GitHub API issues, Ollama connection problems, etc.)

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests (when implemented)
pytest
```

### Code Structure

- `backend.py`: Core functionality for GitHub API integration and Ollama LLM interaction
- `main.py`: FastAPI application with REST endpoints
- `requirements.txt`: Python dependencies
- `README.md`: This documentation

### Adding New Features

1. **New LLM Models**: Modify the `_create_review_prompt()` method in `backend.py`
2. **Additional GitHub Data**: Extend the `fetch_pr_metadata()` method
3. **New API Endpoints**: Add routes in `main.py`

## Troubleshooting

### Common Issues

1. **"GitHub token not configured"**
   - Ensure `GITHUB_TOKEN` environment variable is set
   - Verify the token has correct permissions

2. **"LLM feedback request failed"**
   - Check if Ollama is running: `ollama list`
   - Verify the model is installed: `ollama pull mistral`
   - Test Ollama directly: `ollama run mistral "Hello"`

3. **"Pull Request not found"**
   - Verify the repository owner, name, and PR number
   - Check if the PR exists and is accessible with your token

4. **Rate Limiting**
   - GitHub API has rate limits
   - Consider implementing caching for repeated requests

### Logs

The application logs important events. Check the console output for:
- GitHub API requests
- Ollama model interactions
- Error details

## License

This project is open source. Feel free to modify and distribute according to your needs.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the logs for error details
3. Ensure all prerequisites are met
4. Create an issue with detailed information
