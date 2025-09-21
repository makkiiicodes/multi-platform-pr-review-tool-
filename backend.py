"""
Multi-Platform Pull Request Review Tool Backend

This module provides functionality to fetch Pull Requests from multiple git servers
(GitHub, GitLab, Bitbucket) and get comprehensive LLM feedback with code quality analysis.
"""

import os
import ollama
from typing import Dict, List, Optional, Tuple
import logging
from git_adapters import GitAdapterFactory, GitServerType, PRInfo
from code_analyzer import CodeAnalyzer, CodeIssue, QualityScore, generate_inline_comments

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MultiPlatformPRReviewer:
    """
    A comprehensive PR reviewer that supports multiple git platforms with advanced code analysis.
    """
    
    def __init__(self, server_type: GitServerType, token: Optional[str] = None, llm_model: Optional[str] = None):
        """
        Initialize the Multi-Platform PR Reviewer.
        
        Args:
            server_type: Type of git server (GitHub, GitLab, Bitbucket)
            token: Personal access token for the git server
            llm_model: Ollama model name. If None, will use 'mistral' or get from environment.
        """
        self.server_type = server_type
        self.token = token or self._get_token_for_server(server_type)
        self.llm_model = llm_model or os.getenv('LLM_MODEL_NAME', 'mistral')
        
        if not self.token:
            raise ValueError(f"{server_type.value.title()} token is required. Set the appropriate environment variable.")
        
        # Create git adapter
        self.git_adapter = GitAdapterFactory.create_adapter(server_type, self.token)
        
        # Initialize code analyzer
        self.code_analyzer = CodeAnalyzer()
        
        logger.info(f"Initialized {server_type.value.title()} PR Reviewer with model: {self.llm_model}")
    
    def _get_token_for_server(self, server_type: GitServerType) -> Optional[str]:
        """Get token from environment variables based on server type."""
        token_env_vars = {
            GitServerType.GITHUB: 'GITHUB_TOKEN',
            GitServerType.GITLAB: 'GITLAB_TOKEN',
            GitServerType.BITBUCKET: 'BITBUCKET_TOKEN'
        }
        
        env_var = token_env_vars.get(server_type)
        return os.getenv(env_var) if env_var else None
    
    def fetch_pr_info(self, owner: str, repo: str, pr_number: int) -> PRInfo:
        """
        Fetch comprehensive PR information using the appropriate git adapter.
        
        Args:
            owner: Repository owner (username or organization)
            repo: Repository name
            pr_number: Pull Request/Merge Request number
            
        Returns:
            PRInfo object containing all PR data
            
        Raises:
            Exception: If API request fails or PR not found
        """
        try:
            logger.info(f"Fetching PR info for {owner}/{repo}#{pr_number} from {self.server_type.value}")
            pr_info = self.git_adapter.fetch_pr_info(owner, repo, pr_number)
            logger.info(f"Successfully fetched PR info: {pr_info.title}")
            return pr_info
            
        except Exception as e:
            logger.error(f"Failed to fetch PR info: {e}")
            raise Exception(f"Failed to fetch PR from {self.server_type.value}: {e}")
    
    def analyze_code_quality(self, pr_info: PRInfo) -> Tuple[List[CodeIssue], QualityScore]:
        """
        Perform comprehensive code quality analysis.
        
        Args:
            pr_info: PR information containing diff and file data
            
        Returns:
            Tuple of (issues list, quality score)
        """
        try:
            logger.info("Starting comprehensive code quality analysis")
            issues, quality_score = self.code_analyzer.analyze_diff(
                pr_info.diff_content, 
                pr_info.files_changed
            )
            logger.info(f"Analysis complete: {len(issues)} issues found, overall score: {quality_score.overall_score}")
            return issues, quality_score
            
        except Exception as e:
            logger.error(f"Code analysis failed: {e}")
            raise Exception(f"Code quality analysis failed: {e}")
    
    def get_llm_feedback(self, pr_info: PRInfo, code_issues: List[CodeIssue], quality_score: QualityScore) -> str:
        """
        Get enhanced LLM feedback incorporating code analysis results.
        
        Args:
            pr_info: PR information
            code_issues: List of code quality issues
            quality_score: Quality score object
            
        Returns:
            Enhanced LLM feedback as string
            
        Raises:
            Exception: If Ollama request fails
        """
        try:
            # Prepare the enhanced prompt for the LLM
            prompt = self._create_enhanced_review_prompt(pr_info, code_issues, quality_score)
            
            logger.info(f"Requesting enhanced LLM feedback from {self.llm_model}")
            
            # Call Ollama chat API
            response = ollama.chat(
                model=self.llm_model,
                messages=[
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ]
            )
            
            feedback = response['message']['content']
            logger.info("Successfully received enhanced LLM feedback")
            
            return feedback
            
        except Exception as e:
            logger.error(f"Failed to get LLM feedback: {e}")
            raise Exception(f"LLM feedback request failed: {e}")
    
    def _create_enhanced_review_prompt(self, pr_info: PRInfo, code_issues: List[CodeIssue], quality_score: QualityScore) -> str:
        """
        Create an enhanced prompt incorporating code analysis results.
        
        Args:
            pr_info: PR information
            code_issues: List of code quality issues
            quality_score: Quality score object
            
        Returns:
            Enhanced formatted prompt string
        """
        files_list = "\n".join(f"- {file}" for file in pr_info.files_changed)
        
        # Format code issues by severity
        critical_issues = [i for i in code_issues if i.severity.value == "critical"]
        high_issues = [i for i in code_issues if i.severity.value == "high"]
        medium_issues = [i for i in code_issues if i.severity.value == "medium"]
        
        issues_summary = ""
        if critical_issues:
            issues_summary += f"\n**CRITICAL ISSUES ({len(critical_issues)}):**\n"
            for issue in critical_issues[:5]:  # Limit to top 5
                issues_summary += f"- Line {issue.line_number}: {issue.message}\n"
        
        if high_issues:
            issues_summary += f"\n**HIGH PRIORITY ISSUES ({len(high_issues)}):**\n"
            for issue in high_issues[:5]:
                issues_summary += f"- Line {issue.line_number}: {issue.message}\n"
        
        if medium_issues:
            issues_summary += f"\n**MEDIUM PRIORITY ISSUES ({len(medium_issues)}):**\n"
            for issue in medium_issues[:3]:
                issues_summary += f"- Line {issue.line_number}: {issue.message}\n"
        
        prompt = f"""Please provide a comprehensive code review for this Pull Request from {self.server_type.value.upper()}.

**Pull Request Information:**
- Title: {pr_info.title}
- Author: {pr_info.author}
- Files Changed: {len(pr_info.files_changed)} files
- Additions: {pr_info.additions} lines
- Deletions: {pr_info.deletions} lines
- Commits: {pr_info.commits_count}

**Quality Score: {quality_score.overall_score}/100**
- Structure: {quality_score.structure_score}/100
- Readability: {quality_score.readability_score}/100
- Security: {quality_score.security_score}/100
- Performance: {quality_score.performance_score}/100
- Maintainability: {quality_score.maintainability_score}/100

**Files Changed:**
{files_list}

**Automated Code Analysis Results:**
{issues_summary}

**Diff Content:**
```
{pr_info.diff_content[:3000]}...
```

Please provide a comprehensive review covering:
1. **Overall Assessment** - Based on the quality score and automated analysis
2. **Critical Issues** - Address any critical or high-priority issues found
3. **Code Quality** - Structure, readability, and best practices
4. **Security Review** - Potential vulnerabilities and security concerns
5. **Performance Analysis** - Efficiency and optimization opportunities
6. **Maintainability** - Long-term code health and technical debt
7. **Specific Recommendations** - Actionable improvements
8. **Approval Recommendation** - Should this PR be approved, needs changes, or rejected?

Focus on the most impactful issues and provide specific, actionable feedback."""
        
        return prompt
    
    def review_pr(self, owner: str, repo: str, pr_number: int) -> Dict:
        """
        Complete comprehensive PR review process with multi-platform support and code analysis.
        
        Args:
            owner: Repository owner (username or organization)
            repo: Repository name
            pr_number: Pull Request/Merge Request number
            
        Returns:
            Dictionary containing comprehensive PR review information
            
        Raises:
            Exception: If any step of the review process fails
        """
        try:
            logger.info(f"Starting comprehensive review process for {owner}/{repo}#{pr_number} on {self.server_type.value}")
            
            # Fetch comprehensive PR information
            pr_info = self.fetch_pr_info(owner, repo, pr_number)
            
            # Perform code quality analysis
            code_issues, quality_score = self.analyze_code_quality(pr_info)
            
            # Get enhanced LLM feedback
            llm_feedback = self.get_llm_feedback(pr_info, code_issues, quality_score)
            
            # Generate inline comments for git platforms
            inline_comments = generate_inline_comments(code_issues)
            
            # Compile comprehensive result
            result = {
                # Basic PR information
                "pr_number": pr_info.pr_number,
                "title": pr_info.title,
                "author": pr_info.author,
                "url": pr_info.url,
                "state": pr_info.state,
                "created_at": pr_info.created_at,
                "updated_at": pr_info.updated_at,
                "description": pr_info.description,
                "base_branch": pr_info.base_branch,
                "head_branch": pr_info.head_branch,
                
                # File and change information
                "files_changed": pr_info.files_changed,
                "commits_count": pr_info.commits_count,
                "additions": pr_info.additions,
                "deletions": pr_info.deletions,
                
                # Code quality analysis
                "quality_score": {
                    "overall": quality_score.overall_score,
                    "structure": quality_score.structure_score,
                    "readability": quality_score.readability_score,
                    "security": quality_score.security_score,
                    "performance": quality_score.performance_score,
                    "maintainability": quality_score.maintainability_score
                },
                
                # Issues breakdown
                "issues_summary": {
                    "total": quality_score.issues_count,
                    "critical": quality_score.critical_issues,
                    "high": quality_score.high_issues,
                    "medium": quality_score.medium_issues,
                    "low": quality_score.low_issues
                },
                
                # Detailed issues
                "code_issues": [
                    {
                        "line_number": issue.line_number,
                        "issue_type": issue.issue_type,
                        "severity": issue.severity.value,
                        "message": issue.message,
                        "suggestion": issue.suggestion,
                        "file_path": issue.file_path,
                        "code_snippet": issue.code_snippet
                    }
                    for issue in code_issues
                ],
                
                # LLM feedback
                "llm_feedback": llm_feedback,
                
                # Inline comments for git platforms
                "inline_comments": inline_comments,
                
                # Server information
                "server_type": self.server_type.value,
                "review_timestamp": pr_info.updated_at
            }
            
            logger.info(f"Successfully completed comprehensive review for {owner}/{repo}#{pr_number}")
            logger.info(f"Quality Score: {quality_score.overall_score}/100, Issues: {quality_score.issues_count}")
            return result
            
        except Exception as e:
            logger.error(f"Review process failed for {owner}/{repo}#{pr_number}: {e}")
            raise


def review_pr_multi_platform(server_type: str, owner: str, repo: str, pr_number: int, 
                           token: Optional[str] = None, llm_model: Optional[str] = None) -> Dict:
    """
    Convenience function to review a Pull Request from any supported git platform.
    
    Args:
        server_type: Git server type ('github', 'gitlab', 'bitbucket')
        owner: Repository owner
        repo: Repository name
        pr_number: Pull Request/Merge Request number
        token: Personal access token (optional, will use env var if not provided)
        llm_model: Ollama model name (optional, will use env var or 'mistral' if not provided)
        
    Returns:
        Dictionary containing comprehensive PR review information
        
    Raises:
        Exception: If review process fails
    """
    try:
        git_server_type = GitServerType(server_type.lower())
    except ValueError:
        raise ValueError(f"Unsupported server type: {server_type}. Supported types: github, gitlab, bitbucket")
    
    reviewer = MultiPlatformPRReviewer(server_type=git_server_type, token=token, llm_model=llm_model)
    return reviewer.review_pr(owner, repo, pr_number)


def review_github_pr(owner: str, repo: str, pr_number: int, 
                    github_token: Optional[str] = None, 
                    llm_model: Optional[str] = None) -> Dict:
    """
    Convenience function to review a GitHub Pull Request (backward compatibility).
    
    Args:
        owner: GitHub repository owner
        repo: Repository name
        pr_number: Pull Request number
        github_token: GitHub personal access token (optional, will use env var if not provided)
        llm_model: Ollama model name (optional, will use env var or 'mistral' if not provided)
        
    Returns:
        Dictionary containing comprehensive PR review information
        
    Raises:
        Exception: If review process fails
    """
    return review_pr_multi_platform('github', owner, repo, pr_number, github_token, llm_model)


def review_gitlab_mr(owner: str, repo: str, mr_number: int, 
                    gitlab_token: Optional[str] = None, 
                    llm_model: Optional[str] = None) -> Dict:
    """
    Convenience function to review a GitLab Merge Request.
    
    Args:
        owner: GitLab project owner/group
        repo: Repository name
        mr_number: Merge Request number
        gitlab_token: GitLab personal access token (optional, will use env var if not provided)
        llm_model: Ollama model name (optional, will use env var or 'mistral' if not provided)
        
    Returns:
        Dictionary containing comprehensive MR review information
        
    Raises:
        Exception: If review process fails
    """
    return review_pr_multi_platform('gitlab', owner, repo, mr_number, gitlab_token, llm_model)


def review_bitbucket_pr(owner: str, repo: str, pr_number: int, 
                       bitbucket_token: Optional[str] = None, 
                       llm_model: Optional[str] = None) -> Dict:
    """
    Convenience function to review a Bitbucket Pull Request.
    
    Args:
        owner: Bitbucket repository owner
        repo: Repository name
        pr_number: Pull Request number
        bitbucket_token: Bitbucket app password (optional, will use env var if not provided)
        llm_model: Ollama model name (optional, will use env var or 'mistral' if not provided)
        
    Returns:
        Dictionary containing comprehensive PR review information
        
    Raises:
        Exception: If review process fails
    """
    return review_pr_multi_platform('bitbucket', owner, repo, pr_number, bitbucket_token, llm_model)
