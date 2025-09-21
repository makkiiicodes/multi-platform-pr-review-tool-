"""
Git Server Adapters for Multi-Platform PR Review Tool

This module provides adapters for different git servers (GitHub, GitLab, Bitbucket)
to enable unified PR/MR fetching and analysis across platforms.
"""

import os
import requests
import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class GitServerType(Enum):
    """Supported git server types."""
    GITHUB = "github"
    GITLAB = "gitlab"
    BITBUCKET = "bitbucket"


@dataclass
class PRInfo:
    """Unified PR/MR information structure."""
    pr_number: int
    title: str
    author: str
    url: str
    state: str
    created_at: str
    updated_at: str
    files_changed: List[str]
    diff_content: str
    description: str = ""
    base_branch: str = ""
    head_branch: str = ""
    commits_count: int = 0
    additions: int = 0
    deletions: int = 0


class GitAdapter(ABC):
    """Abstract base class for git server adapters."""
    
    def __init__(self, token: Optional[str] = None):
        self.token = token
        self.headers = self._get_headers()
    
    @abstractmethod
    def _get_headers(self) -> Dict[str, str]:
        """Get headers for API requests."""
        pass
    
    @abstractmethod
    def fetch_pr_info(self, owner: str, repo: str, pr_number: int) -> PRInfo:
        """Fetch PR/MR information."""
        pass
    
    @abstractmethod
    def get_api_base_url(self) -> str:
        """Get base API URL for the git server."""
        pass


class GitHubAdapter(GitAdapter):
    """GitHub API adapter."""
    
    def _get_headers(self) -> Dict[str, str]:
        return {
            'Authorization': f'token {self.token}',
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'PR-Review-Tool/1.0'
        }
    
    def get_api_base_url(self) -> str:
        return "https://api.github.com"
    
    def fetch_pr_info(self, owner: str, repo: str, pr_number: int) -> PRInfo:
        """Fetch GitHub PR information."""
        base_url = self.get_api_base_url()
        
        # Fetch PR metadata
        pr_url = f"{base_url}/repos/{owner}/{repo}/pulls/{pr_number}"
        pr_response = requests.get(pr_url, headers=self.headers)
        pr_response.raise_for_status()
        pr_data = pr_response.json()
        
        # Fetch changed files
        files_url = f"{base_url}/repos/{owner}/{repo}/pulls/{pr_number}/files"
        files_response = requests.get(files_url, headers=self.headers)
        files_response.raise_for_status()
        files_data = files_response.json()
        
        # Fetch diff content
        diff_headers = self.headers.copy()
        diff_headers['Accept'] = 'application/vnd.github.v3.diff'
        diff_response = requests.get(pr_url, headers=diff_headers)
        diff_response.raise_for_status()
        diff_content = diff_response.text
        
        # Calculate statistics
        additions = sum(file.get('additions', 0) for file in files_data)
        deletions = sum(file.get('deletions', 0) for file in files_data)
        
        return PRInfo(
            pr_number=pr_data['number'],
            title=pr_data['title'],
            author=pr_data['user']['login'],
            url=pr_data['html_url'],
            state=pr_data['state'],
            created_at=pr_data['created_at'],
            updated_at=pr_data['updated_at'],
            files_changed=[file['filename'] for file in files_data],
            diff_content=diff_content,
            description=pr_data.get('body', ''),
            base_branch=pr_data['base']['ref'],
            head_branch=pr_data['head']['ref'],
            commits_count=pr_data['commits'],
            additions=additions,
            deletions=deletions
        )


class GitLabAdapter(GitAdapter):
    """GitLab API adapter."""
    
    def _get_headers(self) -> Dict[str, str]:
        return {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json'
        }
    
    def get_api_base_url(self) -> str:
        # Support both GitLab.com and self-hosted instances
        gitlab_url = os.getenv('GITLAB_URL', 'https://gitlab.com')
        return f"{gitlab_url}/api/v4"
    
    def fetch_pr_info(self, owner: str, repo: str, pr_number: int) -> PRInfo:
        """Fetch GitLab MR information."""
        base_url = self.get_api_base_url()
        
        # GitLab uses project ID format: owner/repo
        project_id = f"{owner}/{repo}"
        
        # Fetch MR metadata
        mr_url = f"{base_url}/projects/{requests.utils.quote(project_id, safe='')}/merge_requests/{pr_number}"
        mr_response = requests.get(mr_url, headers=self.headers)
        mr_response.raise_for_status()
        mr_data = mr_response.json()
        
        # Fetch changed files
        changes_url = f"{base_url}/projects/{requests.utils.quote(project_id, safe='')}/merge_requests/{pr_number}/changes"
        changes_response = requests.get(changes_url, headers=self.headers)
        changes_response.raise_for_status()
        changes_data = changes_response.json()
        
        # Fetch diff content
        diff_url = f"{base_url}/projects/{requests.utils.quote(project_id, safe='')}/merge_requests/{pr_number}/diffs"
        diff_response = requests.get(diff_url, headers=self.headers)
        diff_response.raise_for_status()
        diff_content = diff_response.text
        
        # Extract file changes
        files_changed = []
        additions = 0
        deletions = 0
        
        for change in changes_data.get('changes', []):
            files_changed.append(change['new_path'])
            additions += change.get('diff', '').count('\n+') - change.get('diff', '').count('\n+++')
            deletions += change.get('diff', '').count('\n-') - change.get('diff', '').count('\n---')
        
        return PRInfo(
            pr_number=mr_data['iid'],
            title=mr_data['title'],
            author=mr_data['author']['username'],
            url=mr_data['web_url'],
            state=mr_data['state'],
            created_at=mr_data['created_at'],
            updated_at=mr_data['updated_at'],
            files_changed=files_changed,
            diff_content=diff_content,
            description=mr_data.get('description', ''),
            base_branch=mr_data['target_branch'],
            head_branch=mr_data['source_branch'],
            commits_count=mr_data.get('commits_count', 0),
            additions=additions,
            deletions=deletions
        )


class BitbucketAdapter(GitAdapter):
    """Bitbucket API adapter."""
    
    def _get_headers(self) -> Dict[str, str]:
        return {
            'Authorization': f'Bearer {self.token}',
            'Accept': 'application/json'
        }
    
    def get_api_base_url(self) -> str:
        return "https://api.bitbucket.org/2.0"
    
    def fetch_pr_info(self, owner: str, repo: str, pr_number: int) -> PRInfo:
        """Fetch Bitbucket PR information."""
        base_url = self.get_api_base_url()
        
        # Fetch PR metadata
        pr_url = f"{base_url}/repositories/{owner}/{repo}/pullrequests/{pr_number}"
        pr_response = requests.get(pr_url, headers=self.headers)
        pr_response.raise_for_status()
        pr_data = pr_response.json()
        
        # Fetch diff content
        diff_url = f"{base_url}/repositories/{owner}/{repo}/pullrequests/{pr_number}/diff"
        diff_response = requests.get(diff_url, headers=self.headers)
        diff_response.raise_for_status()
        diff_content = diff_response.text
        
        # Extract file changes from diff
        files_changed = []
        additions = 0
        deletions = 0
        
        for line in diff_content.split('\n'):
            if line.startswith('diff --git'):
                # Extract filename from diff header
                parts = line.split()
                if len(parts) >= 4:
                    filename = parts[3].replace('b/', '')
                    files_changed.append(filename)
            elif line.startswith('+') and not line.startswith('+++'):
                additions += 1
            elif line.startswith('-') and not line.startswith('---'):
                deletions += 1
        
        return PRInfo(
            pr_number=pr_data['id'],
            title=pr_data['title'],
            author=pr_data['author']['display_name'],
            url=f"https://bitbucket.org/{owner}/{repo}/pull-requests/{pr_number}",
            state=pr_data['state'],
            created_at=pr_data['created_on'],
            updated_at=pr_data['updated_on'],
            files_changed=files_changed,
            diff_content=diff_content,
            description=pr_data.get('description', {}).get('raw', ''),
            base_branch=pr_data['destination']['branch']['name'],
            head_branch=pr_data['source']['branch']['name'],
            commits_count=len(pr_data.get('commits', [])),
            additions=additions,
            deletions=deletions
        )


class GitAdapterFactory:
    """Factory for creating git server adapters."""
    
    @staticmethod
    def create_adapter(server_type: GitServerType, token: Optional[str] = None) -> GitAdapter:
        """Create a git adapter for the specified server type."""
        if server_type == GitServerType.GITHUB:
            return GitHubAdapter(token)
        elif server_type == GitServerType.GITLAB:
            return GitLabAdapter(token)
        elif server_type == GitServerType.BITBUCKET:
            return BitbucketAdapter(token)
        else:
            raise ValueError(f"Unsupported git server type: {server_type}")


def get_adapter_for_url(url: str, token: Optional[str] = None) -> GitAdapter:
    """Automatically detect git server type from URL and create appropriate adapter."""
    url_lower = url.lower()
    
    if 'github.com' in url_lower:
        return GitAdapterFactory.create_adapter(GitServerType.GITHUB, token)
    elif 'gitlab.com' in url_lower or 'gitlab' in url_lower:
        return GitAdapterFactory.create_adapter(GitServerType.GITLAB, token)
    elif 'bitbucket.org' in url_lower or 'bitbucket' in url_lower:
        return GitAdapterFactory.create_adapter(GitServerType.BITBUCKET, token)
    else:
        raise ValueError(f"Unable to detect git server type from URL: {url}")
