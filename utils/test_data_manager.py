"""
Test Data Management and Cleanup Utilities
Handles test data creation, tracking, and cleanup for GitHub QA Automation
"""

import os
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from loguru import logger
# GitHubAPIClient will be imported locally when needed
from utils.test_helpers import TestDataGenerator, FileOperations
import config


class TestDataManager:
    """Manages test data creation, tracking, and cleanup"""
    
    def __init__(self, api_client):
        self.api_client = api_client
        self.test_data = TestDataGenerator()
        self.file_ops = FileOperations()
        
        # Track created resources
        self.created_repositories = []
        self.created_issues = []
        self.created_pull_requests = []
        self.created_branches = []
        self.created_files = []
        
        # Test data directory
        self.test_data_dir = "test_data"
        self.file_ops.create_test_directory(self.test_data_dir)
    
    def create_test_repository(self, name: str = None, description: str = None, 
                             private: bool = False, auto_init: bool = True) -> Dict[str, Any]:
        """Create a test repository and track it"""
        if not name:
            name = self.test_data.generate_repository_name()
        
        if not description:
            description = f"Test repository created on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        logger.info(f"Creating test repository: {name}")
        
        repo_data = self.api_client.create_repository(
            name=name,
            description=description,
            private=private,
            auto_init=auto_init
        )
        
        # Track the repository
        self.created_repositories.append({
            'name': name,
            'full_name': repo_data['full_name'],
            'created_at': datetime.now().isoformat(),
            'private': private,
            'data': repo_data
        })
        
        # Save to file
        self._save_tracking_data()
        
        logger.info(f"Test repository created and tracked: {name}")
        return repo_data
    
    def create_test_file(self, repo_name: str, filename: str = None, 
                        content: str = None, branch: str = 'main') -> Dict[str, Any]:
        """Create a test file and track it"""
        if not filename:
            filename = f"test_file_{int(time.time())}.md"
        
        if not content:
            content = self.test_data.generate_file_content(filename)
        
        logger.info(f"Creating test file: {filename} in {repo_name}")
        
        file_data = self.api_client.create_file(
            owner=config.TEST_USERNAME,
            repo=repo_name,
            path=filename,
            content=content,
            message=f"Add test file {filename}",
            branch=branch
        )
        
        # Track the file
        self.created_files.append({
            'repo_name': repo_name,
            'filename': filename,
            'branch': branch,
            'created_at': datetime.now().isoformat(),
            'data': file_data
        })
        
        # Save to file
        self._save_tracking_data()
        
        logger.info(f"Test file created and tracked: {filename}")
        return file_data
    
    def create_test_branch(self, repo_name: str, branch_name: str = None, 
                          from_branch: str = 'main') -> Dict[str, Any]:
        """Create a test branch and track it"""
        if not branch_name:
            branch_name = f"test-branch-{int(time.time())}"
        
        logger.info(f"Creating test branch: {branch_name} in {repo_name}")
        
        branch_data = self.api_client.create_branch(
            owner=config.TEST_USERNAME,
            repo=repo_name,
            branch_name=branch_name,
            from_branch=from_branch
        )
        
        # Track the branch
        self.created_branches.append({
            'repo_name': repo_name,
            'branch_name': branch_name,
            'from_branch': from_branch,
            'created_at': datetime.now().isoformat(),
            'data': branch_data
        })
        
        # Save to file
        self._save_tracking_data()
        
        logger.info(f"Test branch created and tracked: {branch_name}")
        return branch_data
    
    def create_test_issue(self, repo_name: str, title: str = None, 
                         body: str = None, labels: List[str] = None) -> Dict[str, Any]:
        """Create a test issue and track it"""
        if not title:
            title = self.test_data.generate_issue_title()
        
        if not body:
            body = self.test_data.generate_issue_body()
        
        if not labels:
            labels = ["test", "automation"]
        
        logger.info(f"Creating test issue: {title} in {repo_name}")
        
        issue_data = self.api_client.create_issue(
            owner=config.TEST_USERNAME,
            repo=repo_name,
            title=title,
            body=body,
            labels=labels
        )
        
        # Track the issue
        self.created_issues.append({
            'repo_name': repo_name,
            'issue_number': issue_data['number'],
            'title': title,
            'created_at': datetime.now().isoformat(),
            'data': issue_data
        })
        
        # Save to file
        self._save_tracking_data()
        
        logger.info(f"Test issue created and tracked: {title}")
        return issue_data
    
    def create_test_pull_request(self, repo_name: str, title: str = None, 
                                body: str = None, head_branch: str = None, 
                                base_branch: str = 'main') -> Dict[str, Any]:
        """Create a test pull request and track it"""
        if not title:
            title = self.test_data.generate_pull_request_title()
        
        if not body:
            body = self.test_data.generate_pull_request_body()
        
        if not head_branch:
            head_branch = f"test-pr-branch-{int(time.time())}"
            # Create the branch first
            self.create_test_branch(repo_name, head_branch, base_branch)
        
        logger.info(f"Creating test pull request: {title} in {repo_name}")
        
        pr_data = self.api_client.create_pull_request(
            owner=config.TEST_USERNAME,
            repo=repo_name,
            title=title,
            head=head_branch,
            base=base_branch,
            body=body
        )
        
        # Track the pull request
        self.created_pull_requests.append({
            'repo_name': repo_name,
            'pr_number': pr_data['number'],
            'title': title,
            'head_branch': head_branch,
            'base_branch': base_branch,
            'created_at': datetime.now().isoformat(),
            'data': pr_data
        })
        
        # Save to file
        self._save_tracking_data()
        
        logger.info(f"Test pull request created and tracked: {title}")
        return pr_data
    
    def create_comprehensive_test_data(self, repo_name: str = None) -> Dict[str, Any]:
        """Create comprehensive test data for a repository"""
        if not repo_name:
            repo_name = self.test_data.generate_repository_name()
        
        logger.info(f"Creating comprehensive test data for repository: {repo_name}")
        
        # Create repository
        repo_data = self.create_test_repository(repo_name)
        
        # Create files
        files = [
            ("README.md", self.test_data.generate_file_content("README.md")),
            ("test.py", self.test_data.generate_file_content("test.py")),
            ("config.json", self.test_data.generate_file_content("config.json")),
            ("docs.md", self.test_data.generate_file_content("docs.md"))
        ]
        
        created_files = []
        for filename, content in files:
            file_data = self.create_test_file(repo_name, filename, content)
            created_files.append(file_data)
        
        # Create branches
        branches = ["feature/test-feature", "bugfix/test-fix", "hotfix/test-hotfix"]
        created_branches = []
        
        for branch_name in branches:
            branch_data = self.create_test_branch(repo_name, branch_name)
            created_branches.append(branch_data)
        
        # Create issues
        issues = []
        for i in range(3):
            issue_data = self.create_test_issue(
                repo_name, 
                f"Test Issue {i+1}",
                f"This is test issue number {i+1}",
                ["test", f"priority-{i+1}"]
            )
            issues.append(issue_data)
        
        # Create pull requests
        prs = []
        for i, branch_name in enumerate(branches):
            pr_data = self.create_test_pull_request(
                repo_name,
                f"Test PR {i+1} - {branch_name}",
                f"This is test PR for {branch_name}",
                branch_name
            )
            prs.append(pr_data)
        
        comprehensive_data = {
            'repository': repo_data,
            'files': created_files,
            'branches': created_branches,
            'issues': issues,
            'pull_requests': prs,
            'created_at': datetime.now().isoformat()
        }
        
        # Save comprehensive data
        self.file_ops.save_test_data(
            comprehensive_data, 
            f"comprehensive_test_data_{repo_name}.json"
        )
        
        logger.info(f"Comprehensive test data created for: {repo_name}")
        return comprehensive_data
    
    def cleanup_repository(self, repo_name: str) -> bool:
        """Clean up a specific repository and all its resources"""
        logger.info(f"Cleaning up repository: {repo_name}")
        
        try:
            # Delete repository (this will delete all associated resources)
            result = self.api_client.delete_repository(config.TEST_USERNAME, repo_name)
            
            if result:
                # Remove from tracking
                self.created_repositories = [
                    repo for repo in self.created_repositories 
                    if repo['name'] != repo_name
                ]
                
                # Remove associated files, branches, issues, and PRs
                self.created_files = [
                    file for file in self.created_files 
                    if file['repo_name'] != repo_name
                ]
                
                self.created_branches = [
                    branch for branch in self.created_branches 
                    if branch['repo_name'] != repo_name
                ]
                
                self.created_issues = [
                    issue for issue in self.created_issues 
                    if issue['repo_name'] != repo_name
                ]
                
                self.created_pull_requests = [
                    pr for pr in self.created_pull_requests 
                    if pr['repo_name'] != repo_name
                ]
                
                # Save updated tracking data
                self._save_tracking_data()
                
                logger.info(f"Repository cleaned up successfully: {repo_name}")
                return True
            
        except Exception as e:
            logger.error(f"Failed to cleanup repository {repo_name}: {e}")
            return False
    
    def cleanup_all_test_data(self) -> Dict[str, Any]:
        """Clean up all tracked test data"""
        logger.info("Cleaning up all test data")
        
        cleanup_results = {
            'repositories': {'success': 0, 'failed': 0, 'errors': []},
            'total_cleaned': 0,
            'cleanup_time': datetime.now().isoformat()
        }
        
        # Clean up repositories (this will clean up all associated resources)
        for repo in self.created_repositories.copy():
            repo_name = repo['name']
            try:
                if self.cleanup_repository(repo_name):
                    cleanup_results['repositories']['success'] += 1
                else:
                    cleanup_results['repositories']['failed'] += 1
                    cleanup_results['repositories']['errors'].append(f"Failed to cleanup {repo_name}")
            except Exception as e:
                cleanup_results['repositories']['failed'] += 1
                cleanup_results['repositories']['errors'].append(f"Error cleaning up {repo_name}: {e}")
        
        cleanup_results['total_cleaned'] = cleanup_results['repositories']['success']
        
        # Save cleanup results
        self.file_ops.save_test_data(
            cleanup_results, 
            f"cleanup_results_{int(time.time())}.json"
        )
        
        logger.info(f"Cleanup completed. Success: {cleanup_results['repositories']['success']}, "
                   f"Failed: {cleanup_results['repositories']['failed']}")
        
        return cleanup_results
    
    def cleanup_old_test_data(self, hours_old: int = 24) -> Dict[str, Any]:
        """Clean up test data older than specified hours"""
        logger.info(f"Cleaning up test data older than {hours_old} hours")
        
        cutoff_time = datetime.now() - timedelta(hours=hours_old)
        cleanup_results = {
            'repositories': {'success': 0, 'failed': 0, 'errors': []},
            'total_cleaned': 0,
            'cleanup_time': datetime.now().isoformat(),
            'cutoff_time': cutoff_time.isoformat()
        }
        
        # Find old repositories
        old_repos = [
            repo for repo in self.created_repositories
            if datetime.fromisoformat(repo['created_at']) < cutoff_time
        ]
        
        # Clean up old repositories
        for repo in old_repos:
            repo_name = repo['name']
            try:
                if self.cleanup_repository(repo_name):
                    cleanup_results['repositories']['success'] += 1
                else:
                    cleanup_results['repositories']['failed'] += 1
                    cleanup_results['repositories']['errors'].append(f"Failed to cleanup {repo_name}")
            except Exception as e:
                cleanup_results['repositories']['failed'] += 1
                cleanup_results['repositories']['errors'].append(f"Error cleaning up {repo_name}: {e}")
        
        cleanup_results['total_cleaned'] = cleanup_results['repositories']['success']
        
        logger.info(f"Old data cleanup completed. Success: {cleanup_results['repositories']['success']}, "
                   f"Failed: {cleanup_results['repositories']['failed']}")
        
        return cleanup_results
    
    def get_tracking_summary(self) -> Dict[str, Any]:
        """Get summary of tracked test data"""
        return {
            'repositories': len(self.created_repositories),
            'files': len(self.created_files),
            'branches': len(self.created_branches),
            'issues': len(self.created_issues),
            'pull_requests': len(self.created_pull_requests),
            'last_updated': datetime.now().isoformat()
        }
    
    def _save_tracking_data(self):
        """Save tracking data to file"""
        tracking_data = {
            'repositories': self.created_repositories,
            'files': self.created_files,
            'branches': self.created_branches,
            'issues': self.created_issues,
            'pull_requests': self.created_pull_requests,
            'last_saved': datetime.now().isoformat()
        }
        
        self.file_ops.save_test_data(tracking_data, "test_data_tracking.json")
    
    def load_tracking_data(self):
        """Load tracking data from file"""
        tracking_data = self.file_ops.load_test_data("test_data_tracking.json")
        
        if tracking_data:
            self.created_repositories = tracking_data.get('repositories', [])
            self.created_files = tracking_data.get('files', [])
            self.created_branches = tracking_data.get('branches', [])
            self.created_issues = tracking_data.get('issues', [])
            self.created_pull_requests = tracking_data.get('pull_requests', [])
            
            logger.info("Tracking data loaded from file")
        else:
            logger.info("No existing tracking data found")


class TestEnvironmentManager:
    """Manages test environment setup and teardown"""
    
    def __init__(self, api_client):
        self.api_client = api_client
        self.data_manager = TestDataManager(api_client)
    
    def setup_test_environment(self) -> Dict[str, Any]:
        """Setup test environment with required resources"""
        logger.info("Setting up test environment")
        
        setup_results = {
            'repositories_created': [],
            'setup_time': datetime.now().isoformat(),
            'status': 'success'
        }
        
        try:
            # Create test repositories for different test scenarios
            test_repos = [
                {
                    'name': 'api-test-repo',
                    'description': 'Repository for API testing',
                    'private': False
                },
                {
                    'name': 'ui-test-repo',
                    'description': 'Repository for UI testing',
                    'private': False
                },
                {
                    'name': 'integration-test-repo',
                    'description': 'Repository for integration testing',
                    'private': False
                }
            ]
            
            for repo_config in test_repos:
                repo_data = self.data_manager.create_test_repository(**repo_config)
                setup_results['repositories_created'].append(repo_data['name'])
            
            logger.info("Test environment setup completed successfully")
            
        except Exception as e:
            logger.error(f"Failed to setup test environment: {e}")
            setup_results['status'] = 'failed'
            setup_results['error'] = str(e)
        
        return setup_results
    
    def teardown_test_environment(self) -> Dict[str, Any]:
        """Teardown test environment and clean up resources"""
        logger.info("Tearing down test environment")
        
        teardown_results = self.data_manager.cleanup_all_test_data()
        teardown_results['teardown_time'] = datetime.now().isoformat()
        
        logger.info("Test environment teardown completed")
        return teardown_results
    
    def reset_test_environment(self) -> Dict[str, Any]:
        """Reset test environment by cleaning up and recreating"""
        logger.info("Resetting test environment")
        
        # Teardown existing environment
        teardown_results = self.teardown_test_environment()
        
        # Setup new environment
        setup_results = self.setup_test_environment()
        
        reset_results = {
            'teardown': teardown_results,
            'setup': setup_results,
            'reset_time': datetime.now().isoformat()
        }
        
        logger.info("Test environment reset completed")
        return reset_results
