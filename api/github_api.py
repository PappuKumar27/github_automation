"""
GitHub API Client for automated testing
Handles repository operations, issues, pull requests, and other GitHub API interactions
"""

import requests
import time
from typing import Dict, List, Optional, Any
from loguru import logger
import config


class GitHubAPIClient:
    """GitHub API client for automated testing"""
    
    def __init__(self, token: str, base_url: str = None):
        self.token = token
        self.base_url = base_url or config.GITHUB_API_URL
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'token {token}',
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'GitHub-QA-Automation/1.0'
        })
        self.rate_limit_delay = config.RATE_LIMIT_DELAY
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """Make HTTP request with rate limiting and error handling"""
        url = f"{self.base_url}{endpoint}"
        
        # Add timeout
        kwargs.setdefault('timeout', config.API_TIMEOUT)
        
        logger.debug(f"Making {method} request to: {url}")
        
        for attempt in range(config.API_RETRIES):
            try:
                response = self.session.request(method, url, **kwargs)
                
                # Handle rate limiting
                if response.status_code == 403 and 'rate limit' in response.text.lower():
                    logger.warning("Rate limit exceeded, waiting...")
                    time.sleep(self.rate_limit_delay)
                    continue
                
                # Log response
                logger.debug(f"Response: {response.status_code}")
                
                # Raise for HTTP errors
                response.raise_for_status()
                return response
                
            except requests.exceptions.RequestException as e:
                logger.error(f"Request failed (attempt {attempt + 1}): {e}")
                if attempt == config.API_RETRIES - 1:
                    raise
                time.sleep(1)
        
        raise Exception("Max retries exceeded")
    
    def get_user_info(self) -> Dict[str, Any]:
        """Get authenticated user information"""
        response = self._make_request('GET', '/user')
        return response.json()
    
    def create_repository(self, name: str, description: str = "", private: bool = False, 
                         auto_init: bool = True) -> Dict[str, Any]:
        """Create a new repository"""
        data = {
            'name': name,
            'description': description,
            'private': private,
            'auto_init': auto_init
        }
        
        logger.info(f"Creating repository: {name}")
        response = self._make_request('POST', '/user/repos', json=data)
        return response.json()
    
    def get_repository(self, owner: str, repo: str) -> Dict[str, Any]:
        """Get repository information"""
        response = self._make_request('GET', f'/repos/{owner}/{repo}')
        return response.json()
    
    def delete_repository(self, owner: str, repo: str) -> bool:
        """Delete a repository"""
        logger.info(f"Deleting repository: {owner}/{repo}")
        try:
            self._make_request('DELETE', f'/repos/{owner}/{repo}')
            return True
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"Repository {owner}/{repo} not found")
                return False
            raise
    
    def list_repositories(self, owner: str = None) -> List[Dict[str, Any]]:
        """List repositories for a user or organization"""
        endpoint = f'/users/{owner}/repos' if owner else '/user/repos'
        response = self._make_request('GET', endpoint)
        return response.json()
    
    def create_file(self, owner: str, repo: str, path: str, content: str, 
                   message: str, branch: str = 'main') -> Dict[str, Any]:
        """Create a new file in repository"""
        data = {
            'message': message,
            'content': content.encode('utf-8').decode('base64'),
            'branch': branch
        }
        
        logger.info(f"Creating file {path} in {owner}/{repo}")
        response = self._make_request('PUT', f'/repos/{owner}/{repo}/contents/{path}', json=data)
        return response.json()
    
    def update_file(self, owner: str, repo: str, path: str, content: str, 
                   message: str, sha: str, branch: str = 'main') -> Dict[str, Any]:
        """Update an existing file in repository"""
        data = {
            'message': message,
            'content': content.encode('utf-8').decode('base64'),
            'sha': sha,
            'branch': branch
        }
        
        logger.info(f"Updating file {path} in {owner}/{repo}")
        response = self._make_request('PUT', f'/repos/{owner}/{repo}/contents/{path}', json=data)
        return response.json()
    
    def get_file_content(self, owner: str, repo: str, path: str, 
                        branch: str = 'main') -> Dict[str, Any]:
        """Get file content from repository"""
        response = self._make_request('GET', f'/repos/{owner}/{repo}/contents/{path}?ref={branch}')
        return response.json()
    
    def delete_file(self, owner: str, repo: str, path: str, message: str, 
                   sha: str, branch: str = 'main') -> Dict[str, Any]:
        """Delete a file from repository"""
        data = {
            'message': message,
            'sha': sha,
            'branch': branch
        }
        
        logger.info(f"Deleting file {path} from {owner}/{repo}")
        response = self._make_request('DELETE', f'/repos/{owner}/{repo}/contents/{path}', json=data)
        return response.json()
    
    def create_issue(self, owner: str, repo: str, title: str, body: str = "", 
                    labels: List[str] = None, assignees: List[str] = None) -> Dict[str, Any]:
        """Create a new issue"""
        data = {
            'title': title,
            'body': body,
            'labels': labels or [],
            'assignees': assignees or []
        }
        
        logger.info(f"Creating issue '{title}' in {owner}/{repo}")
        response = self._make_request('POST', f'/repos/{owner}/{repo}/issues', json=data)
        return response.json()
    
    def get_issue(self, owner: str, repo: str, issue_number: int) -> Dict[str, Any]:
        """Get issue details"""
        response = self._make_request('GET', f'/repos/{owner}/{repo}/issues/{issue_number}')
        return response.json()
    
    def list_issues(self, owner: str, repo: str, state: str = 'open', 
                   labels: str = None) -> List[Dict[str, Any]]:
        """List issues for a repository"""
        params = {'state': state}
        if labels:
            params['labels'] = labels
        
        response = self._make_request('GET', f'/repos/{owner}/{repo}/issues', params=params)
        return response.json()
    
    def update_issue(self, owner: str, repo: str, issue_number: int, 
                    title: str = None, body: str = None, state: str = None,
                    labels: List[str] = None, assignees: List[str] = None) -> Dict[str, Any]:
        """Update an existing issue"""
        data = {}
        if title is not None:
            data['title'] = title
        if body is not None:
            data['body'] = body
        if state is not None:
            data['state'] = state
        if labels is not None:
            data['labels'] = labels
        if assignees is not None:
            data['assignees'] = assignees
        
        logger.info(f"Updating issue #{issue_number} in {owner}/{repo}")
        response = self._make_request('PATCH', f'/repos/{owner}/{repo}/issues/{issue_number}', json=data)
        return response.json()
    
    def create_pull_request(self, owner: str, repo: str, title: str, head: str, 
                           base: str, body: str = "") -> Dict[str, Any]:
        """Create a new pull request"""
        data = {
            'title': title,
            'head': head,
            'base': base,
            'body': body
        }
        
        logger.info(f"Creating PR '{title}' in {owner}/{repo}")
        response = self._make_request('POST', f'/repos/{owner}/{repo}/pulls', json=data)
        return response.json()
    
    def get_pull_request(self, owner: str, repo: str, pr_number: int) -> Dict[str, Any]:
        """Get pull request details"""
        response = self._make_request('GET', f'/repos/{owner}/{repo}/pulls/{pr_number}')
        return response.json()
    
    def list_pull_requests(self, owner: str, repo: str, state: str = 'open', 
                          base: str = None, head: str = None) -> List[Dict[str, Any]]:
        """List pull requests for a repository"""
        params = {'state': state}
        if base:
            params['base'] = base
        if head:
            params['head'] = head
        
        response = self._make_request('GET', f'/repos/{owner}/{repo}/pulls', params=params)
        return response.json()
    
    def merge_pull_request(self, owner: str, repo: str, pr_number: int, 
                          commit_title: str = None, commit_message: str = None,
                          merge_method: str = 'merge') -> Dict[str, Any]:
        """Merge a pull request"""
        data = {'merge_method': merge_method}
        if commit_title:
            data['commit_title'] = commit_title
        if commit_message:
            data['commit_message'] = commit_message
        
        logger.info(f"Merging PR #{pr_number} in {owner}/{repo}")
        response = self._make_request('PUT', f'/repos/{owner}/{repo}/pulls/{pr_number}/merge', json=data)
        return response.json()
    
    def create_branch(self, owner: str, repo: str, branch_name: str, 
                     from_branch: str = 'main') -> Dict[str, Any]:
        """Create a new branch"""
        # First get the SHA of the base branch
        ref_response = self._make_request('GET', f'/repos/{owner}/{repo}/git/refs/heads/{from_branch}')
        sha = ref_response.json()['object']['sha']
        
        # Create new branch
        data = {
            'ref': f'refs/heads/{branch_name}',
            'sha': sha
        }
        
        logger.info(f"Creating branch '{branch_name}' from '{from_branch}' in {owner}/{repo}")
        response = self._make_request('POST', f'/repos/{owner}/{repo}/git/refs', json=data)
        return response.json()
    
    def list_branches(self, owner: str, repo: str) -> List[Dict[str, Any]]:
        """List branches for a repository"""
        response = self._make_request('GET', f'/repos/{owner}/{repo}/branches')
        return response.json()
    
    def delete_branch(self, owner: str, repo: str, branch_name: str) -> bool:
        """Delete a branch"""
        logger.info(f"Deleting branch '{branch_name}' from {owner}/{repo}")
        try:
            self._make_request('DELETE', f'/repos/{owner}/{repo}/git/refs/heads/{branch_name}')
            return True
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 422:
                logger.warning(f"Cannot delete branch '{branch_name}' - it may be the default branch")
                return False
            raise
    
    def get_rate_limit(self) -> Dict[str, Any]:
        """Get current rate limit status"""
        response = self._make_request('GET', '/rate_limit')
        return response.json()
    
    def search_repositories(self, query: str, sort: str = 'stars', 
                           order: str = 'desc', per_page: int = 30) -> Dict[str, Any]:
        """Search repositories"""
        params = {
            'q': query,
            'sort': sort,
            'order': order,
            'per_page': per_page
        }
        
        response = self._make_request('GET', '/search/repositories', params=params)
        return response.json()
    
    def search_issues(self, query: str, sort: str = 'created', 
                     order: str = 'desc', per_page: int = 30) -> Dict[str, Any]:
        """Search issues and pull requests"""
        params = {
            'q': query,
            'sort': sort,
            'order': order,
            'per_page': per_page
        }
        
        response = self._make_request('GET', '/search/issues', params=params)
        return response.json()
