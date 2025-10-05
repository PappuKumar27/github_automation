"""
API Test Suite for GitHub Operations
Tests GitHub API functionality including repositories, issues, and pull requests
"""

import pytest
from loguru import logger
from utils.test_helpers import TestDataGenerator, DataValidation
import config


@pytest.mark.api
class TestGitHubAPI:
    """Test suite for GitHub API operations"""
    
    @pytest.fixture(autouse=True)
    def setup_api_tests(self, api_client):
        """Setup for API tests"""
        self.api_client = api_client
        self.test_data = TestDataGenerator()
        self.validator = DataValidation()
        
        # Get user info
        self.user_info = self.api_client.get_user_info()
        self.username = self.user_info['login']
        logger.info(f"Running API tests for user: {self.username}")
    
    def test_get_user_info(self):
        """Test getting authenticated user information"""
        logger.info("Testing get user info")
        
        user_info = self.api_client.get_user_info()
        
        # Validate user info structure
        assert 'login' in user_info
        assert 'id' in user_info
        assert 'email' in user_info
        assert user_info['login'] == self.username
        
        logger.info(f"User info retrieved: {user_info['login']}")
    
    def test_create_and_delete_repository(self):
        """Test repository creation and deletion"""
        logger.info("Testing repository creation and deletion")
        
        # Generate test repository name
        repo_name = self.test_data.generate_repository_name()
        repo_description = "Test repository for API automation"
        
        # Create repository
        repo_data = self.api_client.create_repository(
            name=repo_name,
            description=repo_description,
            private=False,
            auto_init=True
        )
        
        # Validate repository data
        assert self.validator.validate_repository_data(repo_data)
        assert repo_data['name'] == repo_name
        assert repo_data['description'] == repo_description
        assert repo_data['owner']['login'] == self.username
        
        logger.info(f"Repository created: {repo_name}")
        
        # Clean up - delete repository
        delete_result = self.api_client.delete_repository(self.username, repo_name)
        assert delete_result is True
        
        logger.info(f"Repository deleted: {repo_name}")
    
    def test_get_repository(self):
        """Test getting repository information"""
        logger.info("Testing get repository")
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        self.api_client.create_repository(
            name=repo_name,
            description="Test repository for get operation",
            private=False,
            auto_init=True
        )
        
        try:
            # Get repository
            repo_data = self.api_client.get_repository(self.username, repo_name)
            
            # Validate repository data
            assert self.validator.validate_repository_data(repo_data)
            assert repo_data['name'] == repo_name
            assert repo_data['owner']['login'] == self.username
            
            logger.info(f"Repository retrieved: {repo_name}")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
    
    def test_list_repositories(self):
        """Test listing repositories"""
        logger.info("Testing list repositories")
        
        # Get repositories
        repos = self.api_client.list_repositories()
        
        # Validate response
        assert isinstance(repos, list)
        assert len(repos) > 0
        
        # Validate first repository
        if repos:
            assert self.validator.validate_repository_data(repos[0])
        
        logger.info(f"Found {len(repos)} repositories")
    
    def test_create_and_update_file(self):
        """Test file creation and update operations"""
        logger.info("Testing file creation and update")
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        self.api_client.create_repository(
            name=repo_name,
            description="Test repository for file operations",
            private=False,
            auto_init=True
        )
        
        try:
            # Create a file
            filename = "test_file.md"
            content = self.test_data.generate_file_content(filename)
            commit_message = "Add test file"
            
            file_data = self.api_client.create_file(
                owner=self.username,
                repo=repo_name,
                path=filename,
                content=content,
                message=commit_message
            )
            
            # Validate file creation
            assert 'content' in file_data
            assert file_data['content']['name'] == filename
            
            logger.info(f"File created: {filename}")
            
            # Update the file
            new_content = content + "\n\n## Updated Content\nThis file has been updated."
            update_message = "Update test file"
            
            updated_file_data = self.api_client.update_file(
                owner=self.username,
                repo=repo_name,
                path=filename,
                content=new_content,
                message=update_message,
                sha=file_data['content']['sha']
            )
            
            # Validate file update
            assert 'content' in updated_file_data
            assert updated_file_data['content']['name'] == filename
            
            logger.info(f"File updated: {filename}")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
    
    def test_create_and_delete_file(self):
        """Test file deletion"""
        logger.info("Testing file deletion")
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        self.api_client.create_repository(
            name=repo_name,
            description="Test repository for file deletion",
            private=False,
            auto_init=True
        )
        
        try:
            # Create a file first
            filename = "delete_test.md"
            content = self.test_data.generate_file_content(filename)
            
            file_data = self.api_client.create_file(
                owner=self.username,
                repo=repo_name,
                path=filename,
                content=content,
                message="Add file for deletion test"
            )
            
            logger.info(f"File created for deletion test: {filename}")
            
            # Delete the file
            delete_data = self.api_client.delete_file(
                owner=self.username,
                repo=repo_name,
                path=filename,
                message="Delete test file",
                sha=file_data['content']['sha']
            )
            
            # Validate deletion
            assert 'commit' in delete_data
            
            logger.info(f"File deleted: {filename}")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
    
    def test_create_and_update_issue(self):
        """Test issue creation and update"""
        logger.info("Testing issue creation and update")
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        self.api_client.create_repository(
            name=repo_name,
            description="Test repository for issue operations",
            private=False,
            auto_init=True
        )
        
        try:
            # Create an issue
            issue_title = self.test_data.generate_issue_title()
            issue_body = self.test_data.generate_issue_body()
            
            issue_data = self.api_client.create_issue(
                owner=self.username,
                repo=repo_name,
                title=issue_title,
                body=issue_body,
                labels=["bug", "test"]
            )
            
            # Validate issue creation
            assert self.validator.validate_issue_data(issue_data)
            assert issue_data['title'] == issue_title
            assert issue_data['state'] == 'open'
            
            logger.info(f"Issue created: {issue_title}")
            
            # Update the issue
            new_title = issue_title + " - Updated"
            new_body = issue_body + "\n\n## Update\nThis issue has been updated."
            
            updated_issue_data = self.api_client.update_issue(
                owner=self.username,
                repo=repo_name,
                issue_number=issue_data['number'],
                title=new_title,
                body=new_body,
                labels=["enhancement", "test"]
            )
            
            # Validate issue update
            assert self.validator.validate_issue_data(updated_issue_data)
            assert updated_issue_data['title'] == new_title
            
            logger.info(f"Issue updated: {new_title}")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
    
    def test_list_issues(self):
        """Test listing issues"""
        logger.info("Testing list issues")
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        self.api_client.create_repository(
            name=repo_name,
            description="Test repository for issue listing",
            private=False,
            auto_init=True
        )
        
        try:
            # Create a test issue
            issue_title = self.test_data.generate_issue_title()
            issue_body = self.test_data.generate_issue_body()
            
            self.api_client.create_issue(
                owner=self.username,
                repo=repo_name,
                title=issue_title,
                body=issue_body
            )
            
            # List issues
            issues = self.api_client.list_issues(self.username, repo_name)
            
            # Validate response
            assert isinstance(issues, list)
            assert len(issues) > 0
            
            # Validate first issue
            if issues:
                assert self.validator.validate_issue_data(issues[0])
            
            logger.info(f"Found {len(issues)} issues")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
    
    def test_create_pull_request(self):
        """Test pull request creation"""
        logger.info("Testing pull request creation")
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        self.api_client.create_repository(
            name=repo_name,
            description="Test repository for PR operations",
            private=False,
            auto_init=True
        )
        
        try:
            # Create a branch
            branch_name = "feature/test-pr"
            self.api_client.create_branch(
                owner=self.username,
                repo=repo_name,
                branch_name=branch_name,
                from_branch="main"
            )
            
            logger.info(f"Branch created: {branch_name}")
            
            # Create a file in the branch
            filename = "pr_test.md"
            content = self.test_data.generate_file_content(filename)
            
            self.api_client.create_file(
                owner=self.username,
                repo=repo_name,
                path=filename,
                content=content,
                message="Add file for PR test",
                branch=branch_name
            )
            
            logger.info(f"File created in branch: {filename}")
            
            # Create pull request
            pr_title = self.test_data.generate_pull_request_title()
            pr_body = self.test_data.generate_pull_request_body()
            
            pr_data = self.api_client.create_pull_request(
                owner=self.username,
                repo=repo_name,
                title=pr_title,
                head=branch_name,
                base="main",
                body=pr_body
            )
            
            # Validate PR creation
            assert self.validator.validate_pull_request_data(pr_data)
            assert pr_data['title'] == pr_title
            assert pr_data['head']['ref'] == branch_name
            assert pr_data['base']['ref'] == "main"
            
            logger.info(f"Pull request created: {pr_title}")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
    
    def test_list_pull_requests(self):
        """Test listing pull requests"""
        logger.info("Testing list pull requests")
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        self.api_client.create_repository(
            name=repo_name,
            description="Test repository for PR listing",
            private=False,
            auto_init=True
        )
        
        try:
            # Create a branch and PR
            branch_name = "feature/test-pr-list"
            self.api_client.create_branch(
                owner=self.username,
                repo=repo_name,
                branch_name=branch_name,
                from_branch="main"
            )
            
            pr_title = self.test_data.generate_pull_request_title()
            self.api_client.create_pull_request(
                owner=self.username,
                repo=repo_name,
                title=pr_title,
                head=branch_name,
                base="main"
            )
            
            # List pull requests
            prs = self.api_client.list_pull_requests(self.username, repo_name)
            
            # Validate response
            assert isinstance(prs, list)
            assert len(prs) > 0
            
            # Validate first PR
            if prs:
                assert self.validator.validate_pull_request_data(prs[0])
            
            logger.info(f"Found {len(prs)} pull requests")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
    
    def test_branch_operations(self):
        """Test branch creation and listing"""
        logger.info("Testing branch operations")
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        self.api_client.create_repository(
            name=repo_name,
            description="Test repository for branch operations",
            private=False,
            auto_init=True
        )
        
        try:
            # Create a branch
            branch_name = "feature/test-branch"
            branch_data = self.api_client.create_branch(
                owner=self.username,
                repo=repo_name,
                branch_name=branch_name,
                from_branch="main"
            )
            
            # Validate branch creation
            assert 'ref' in branch_data
            assert branch_data['ref'] == f"refs/heads/{branch_name}"
            
            logger.info(f"Branch created: {branch_name}")
            
            # List branches
            branches = self.api_client.list_branches(self.username, repo_name)
            
            # Validate response
            assert isinstance(branches, list)
            assert len(branches) >= 2  # main and our new branch
            
            # Check if our branch is in the list
            branch_names = [branch['name'] for branch in branches]
            assert "main" in branch_names
            assert branch_name in branch_names
            
            logger.info(f"Found {len(branches)} branches")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
    
    def test_search_repositories(self):
        """Test repository search functionality"""
        logger.info("Testing repository search")
        
        # Search for repositories
        search_query = "python"
        search_results = self.api_client.search_repositories(
            query=search_query,
            sort="stars",
            order="desc",
            per_page=10
        )
        
        # Validate response
        assert 'items' in search_results
        assert 'total_count' in search_results
        assert isinstance(search_results['items'], list)
        
        # Validate first result
        if search_results['items']:
            assert self.validator.validate_repository_data(search_results['items'][0])
        
        logger.info(f"Found {search_results['total_count']} repositories matching '{search_query}'")
    
    def test_search_issues(self):
        """Test issue search functionality"""
        logger.info("Testing issue search")
        
        # Search for issues
        search_query = "bug"
        search_results = self.api_client.search_issues(
            query=search_query,
            sort="created",
            order="desc",
            per_page=10
        )
        
        # Validate response
        assert 'items' in search_results
        assert 'total_count' in search_results
        assert isinstance(search_results['items'], list)
        
        # Validate first result
        if search_results['items']:
            assert self.validator.validate_issue_data(search_results['items'][0])
        
        logger.info(f"Found {search_results['total_count']} issues matching '{search_query}'")
    
    def test_rate_limit(self):
        """Test rate limit information"""
        logger.info("Testing rate limit")
        
        rate_limit_data = self.api_client.get_rate_limit()
        
        # Validate response
        assert 'rate' in rate_limit_data
        assert 'limit' in rate_limit_data['rate']
        assert 'remaining' in rate_limit_data['rate']
        assert 'reset' in rate_limit_data['rate']
        
        # Validate values
        assert rate_limit_data['rate']['limit'] > 0
        assert rate_limit_data['rate']['remaining'] >= 0
        assert rate_limit_data['rate']['remaining'] <= rate_limit_data['rate']['limit']
        
        logger.info(f"Rate limit: {rate_limit_data['rate']['remaining']}/{rate_limit_data['rate']['limit']}")
    
    @pytest.mark.slow
    def test_comprehensive_repository_workflow(self):
        """Test comprehensive repository workflow"""
        logger.info("Testing comprehensive repository workflow")
        
        # Create repository
        repo_name = self.test_data.generate_repository_name()
        repo_data = self.api_client.create_repository(
            name=repo_name,
            description="Comprehensive test repository",
            private=False,
            auto_init=True
        )
        
        try:
            # Create multiple files
            files = [
                ("README.md", self.test_data.generate_file_content("README.md")),
                ("test.py", self.test_data.generate_file_content("test.py")),
                ("config.json", self.test_data.generate_file_content("config.json"))
            ]
            
            for filename, content in files:
                self.api_client.create_file(
                    owner=self.username,
                    repo=repo_name,
                    path=filename,
                    content=content,
                    message=f"Add {filename}"
                )
                logger.info(f"Created file: {filename}")
            
            # Create branches
            branches = ["feature/new-feature", "bugfix/fix-issue", "hotfix/critical-fix"]
            
            for branch_name in branches:
                self.api_client.create_branch(
                    owner=self.username,
                    repo=repo_name,
                    branch_name=branch_name,
                    from_branch="main"
                )
                logger.info(f"Created branch: {branch_name}")
            
            # Create issues
            issues = []
            for i in range(3):
                issue_title = f"Test Issue {i+1}"
                issue_body = f"This is test issue number {i+1}"
                
                issue_data = self.api_client.create_issue(
                    owner=self.username,
                    repo=repo_name,
                    title=issue_title,
                    body=issue_body,
                    labels=["test", f"priority-{i+1}"]
                )
                issues.append(issue_data)
                logger.info(f"Created issue: {issue_title}")
            
            # Create pull requests
            prs = []
            for i, branch_name in enumerate(branches):
                pr_title = f"Test PR {i+1} - {branch_name}"
                pr_body = f"This is test PR for {branch_name}"
                
                pr_data = self.api_client.create_pull_request(
                    owner=self.username,
                    repo=repo_name,
                    title=pr_title,
                    head=branch_name,
                    base="main",
                    body=pr_body
                )
                prs.append(pr_data)
                logger.info(f"Created PR: {pr_title}")
            
            # Verify all created items
            repo_info = self.api_client.get_repository(self.username, repo_name)
            assert repo_info['name'] == repo_name
            
            issue_list = self.api_client.list_issues(self.username, repo_name)
            assert len(issue_list) == len(issues)
            
            pr_list = self.api_client.list_pull_requests(self.username, repo_name)
            assert len(pr_list) == len(prs)
            
            branch_list = self.api_client.list_branches(self.username, repo_name)
            assert len(branch_list) == len(branches) + 1  # +1 for main branch
            
            logger.info("Comprehensive workflow test completed successfully")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
            logger.info(f"Cleaned up repository: {repo_name}")
