"""
Integration Test Suite for GitHub QA Automation
Tests combining API and UI operations for comprehensive testing
"""

import pytest
from loguru import logger
from pages.login_page import LoginPage
from pages.repository_page import RepositoryPage
from pages.issue_page import IssuePage
from pages.pull_request_page import PullRequestPage
from utils.test_helpers import TestDataGenerator, DataValidation
import config


@pytest.mark.integration
class TestGitHubIntegration:
    """Integration test suite combining API and UI operations"""
    
    @pytest.fixture(autouse=True)
    def setup_integration_tests(self, api_client):
        """Setup for integration tests"""
        self.api_client = api_client
        self.test_data = TestDataGenerator()
        self.validator = DataValidation()
        
        # Get user info
        self.user_info = self.api_client.get_user_info()
        self.username = self.user_info['login']
        logger.info(f"Running integration tests for user: {self.username}")
    
    def test_api_create_ui_verify_repository(self, authenticated_page):
        """Test creating repository via API and verifying via UI"""
        logger.info("Testing API create - UI verify repository workflow")
        
        # Create repository via API
        repo_name = self.test_data.generate_repository_name()
        repo_description = "Integration test repository"
        
        api_repo_data = self.api_client.create_repository(
            name=repo_name,
            description=repo_description,
            private=False,
            auto_init=True
        )
        
        # Verify via API
        assert self.validator.validate_repository_data(api_repo_data)
        assert api_repo_data['name'] == repo_name
        
        try:
            # Verify via UI
            repo_page = RepositoryPage(authenticated_page)
            repo_page.navigate_to_repository(self.username, repo_name)
            
            # Verify repository details in UI
            assert repo_page.get_repository_title() == repo_name
            assert repo_page.get_repository_description() == repo_description
            
            logger.info(f"Repository verified via UI: {repo_name}")
        
        finally:
            # Clean up via API
            self.api_client.delete_repository(self.username, repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_ui_create_api_verify_repository(self, authenticated_page):
        """Test creating repository via UI and verifying via API"""
        logger.info("Testing UI create - API verify repository workflow")
        
        repo_page = RepositoryPage(authenticated_page)
        
        # Create repository via UI
        repo_name = self.test_data.generate_repository_name()
        repo_description = "UI created integration test repository"
        
        repo_page.create_repository(
            name=repo_name,
            description=repo_description,
            private=False,
            add_readme=True
        )
        
        try:
            # Verify via API
            api_repo_data = self.api_client.get_repository(self.username, repo_name)
            
            assert self.validator.validate_repository_data(api_repo_data)
            assert api_repo_data['name'] == repo_name
            assert api_repo_data['description'] == repo_description
            
            logger.info(f"Repository verified via API: {repo_name}")
        
        finally:
            # Clean up via API
            self.api_client.delete_repository(self.username, repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_api_create_file_ui_verify(self, authenticated_page):
        """Test creating file via API and verifying via UI"""
        logger.info("Testing API create file - UI verify workflow")
        
        # Create repository via API
        repo_name = self.test_data.generate_repository_name()
        self.api_client.create_repository(
            name=repo_name,
            description="File operations integration test",
            private=False,
            auto_init=True
        )
        
        try:
            # Create file via API
            filename = "api_created_file.md"
            content = self.test_data.generate_file_content(filename)
            
            api_file_data = self.api_client.create_file(
                owner=self.username,
                repo=repo_name,
                path=filename,
                content=content,
                message=f"Add {filename} via API"
            )
            
            # Verify file creation via API
            assert 'content' in api_file_data
            assert api_file_data['content']['name'] == filename
            
            # Verify via UI
            repo_page = RepositoryPage(authenticated_page)
            repo_page.navigate_to_repository(self.username, repo_name)
            
            files = repo_page.get_file_list()
            assert filename in files
            
            logger.info(f"File verified via UI: {filename}")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_ui_create_file_api_verify(self, authenticated_page):
        """Test creating file via UI and verifying via API"""
        logger.info("Testing UI create file - API verify workflow")
        
        repo_page = RepositoryPage(authenticated_page)
        
        # Create repository via UI
        repo_name = self.test_data.generate_repository_name()
        repo_page.create_repository(
            name=repo_name,
            description="UI file operations integration test",
            private=False,
            add_readme=True
        )
        
        try:
            # Create file via UI
            filename = "ui_created_file.md"
            content = self.test_data.generate_file_content(filename)
            
            repo_page.create_new_file(
                filename=filename,
                content=content,
                commit_message=f"Add {filename} via UI"
            )
            
            # Verify via API
            api_file_data = self.api_client.get_file_content(
                owner=self.username,
                repo=repo_name,
                path=filename
            )
            
            assert api_file_data['name'] == filename
            
            logger.info(f"File verified via API: {filename}")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_api_create_issue_ui_verify(self, authenticated_page):
        """Test creating issue via API and verifying via UI"""
        logger.info("Testing API create issue - UI verify workflow")
        
        # Create repository via API
        repo_name = self.test_data.generate_repository_name()
        self.api_client.create_repository(
            name=repo_name,
            description="Issue operations integration test",
            private=False,
            auto_init=True
        )
        
        try:
            # Create issue via API
            issue_title = self.test_data.generate_issue_title()
            issue_body = self.test_data.generate_issue_body()
            
            api_issue_data = self.api_client.create_issue(
                owner=self.username,
                repo=repo_name,
                title=issue_title,
                body=issue_body,
                labels=["integration-test", "api-created"]
            )
            
            # Verify issue creation via API
            assert self.validator.validate_issue_data(api_issue_data)
            assert api_issue_data['title'] == issue_title
            assert api_issue_data['state'] == 'open'
            
            # Verify via UI
            issue_page = IssuePage(authenticated_page)
            issue_page.navigate_to_issues(self.username, repo_name)
            
            # Navigate to the specific issue
            issue_page.navigate_to_issue(str(api_issue_data['number']))
            
            # Verify issue details in UI
            assert issue_page.get_issue_title() == issue_title
            assert issue_page.get_issue_state() == "Open"
            
            logger.info(f"Issue verified via UI: {issue_title}")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_ui_create_issue_api_verify(self, authenticated_page):
        """Test creating issue via UI and verifying via API"""
        logger.info("Testing UI create issue - API verify workflow")
        
        repo_page = RepositoryPage(authenticated_page)
        issue_page = IssuePage(authenticated_page)
        
        # Create repository via UI
        repo_name = self.test_data.generate_repository_name()
        repo_page.create_repository(
            name=repo_name,
            description="UI issue operations integration test",
            private=False,
            add_readme=True
        )
        
        try:
            # Create issue via UI
            issue_title = self.test_data.generate_issue_title()
            issue_body = self.test_data.generate_issue_body()
            
            issue_page.navigate_to_issues(self.username, repo_name)
            issue_page.create_issue(
                title=issue_title,
                body=issue_body,
                labels=["integration-test", "ui-created"]
            )
            
            # Get issue number from UI
            issue_number = issue_page.get_issue_number()
            assert issue_number != ""
            
            # Verify via API
            api_issue_data = self.api_client.get_issue(
                owner=self.username,
                repo=repo_name,
                issue_number=int(issue_number)
            )
            
            assert self.validator.validate_issue_data(api_issue_data)
            assert api_issue_data['title'] == issue_title
            assert api_issue_data['state'] == 'open'
            
            logger.info(f"Issue verified via API: {issue_title}")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_api_create_pr_ui_verify(self, authenticated_page):
        """Test creating pull request via API and verifying via UI"""
        logger.info("Testing API create PR - UI verify workflow")
        
        # Create repository via API
        repo_name = self.test_data.generate_repository_name()
        self.api_client.create_repository(
            name=repo_name,
            description="PR operations integration test",
            private=False,
            auto_init=True
        )
        
        try:
            # Create branch and file via API
            branch_name = "feature/integration-test"
            self.api_client.create_branch(
                owner=self.username,
                repo=repo_name,
                branch_name=branch_name,
                from_branch="main"
            )
            
            filename = "pr_test_file.md"
            content = self.test_data.generate_file_content(filename)
            
            self.api_client.create_file(
                owner=self.username,
                repo=repo_name,
                path=filename,
                content=content,
                message=f"Add {filename} for PR test",
                branch=branch_name
            )
            
            # Create PR via API
            pr_title = self.test_data.generate_pull_request_title()
            pr_body = self.test_data.generate_pull_request_body()
            
            api_pr_data = self.api_client.create_pull_request(
                owner=self.username,
                repo=repo_name,
                title=pr_title,
                head=branch_name,
                base="main",
                body=pr_body
            )
            
            # Verify PR creation via API
            assert self.validator.validate_pull_request_data(api_pr_data)
            assert api_pr_data['title'] == pr_title
            assert api_pr_data['head']['ref'] == branch_name
            assert api_pr_data['base']['ref'] == "main"
            
            # Verify via UI
            pr_page = PullRequestPage(authenticated_page)
            pr_page.navigate_to_pull_requests(self.username, repo_name)
            
            # Navigate to the specific PR
            pr_page.navigate_to_pr(str(api_pr_data['number']))
            
            # Verify PR details in UI
            assert pr_page.get_pr_title() == pr_title
            assert pr_page.get_pr_state() == "Open"
            
            logger.info(f"Pull request verified via UI: {pr_title}")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_ui_create_pr_api_verify(self, authenticated_page):
        """Test creating pull request via UI and verifying via API"""
        logger.info("Testing UI create PR - API verify workflow")
        
        repo_page = RepositoryPage(authenticated_page)
        pr_page = PullRequestPage(authenticated_page)
        
        # Create repository via UI
        repo_name = self.test_data.generate_repository_name()
        repo_page.create_repository(
            name=repo_name,
            description="UI PR operations integration test",
            private=False,
            add_readme=True
        )
        
        try:
            # Create branch via UI
            branch_name = "feature/ui-pr-test"
            repo_page.create_branch(branch_name)
            
            # Create file via UI
            filename = "ui_pr_test_file.md"
            content = self.test_data.generate_file_content(filename)
            
            repo_page.create_new_file(
                filename=filename,
                content=content,
                commit_message=f"Add {filename} for UI PR test"
            )
            
            # Create PR via UI
            pr_title = self.test_data.generate_pull_request_title()
            pr_body = self.test_data.generate_pull_request_body()
            
            pr_page.navigate_to_pull_requests(self.username, repo_name)
            pr_page.create_pull_request(
                title=pr_title,
                body=pr_body,
                base_branch="main",
                head_branch=branch_name
            )
            
            # Get PR number from UI
            pr_number = pr_page.get_pr_number()
            assert pr_number != ""
            
            # Verify via API
            api_pr_data = self.api_client.get_pull_request(
                owner=self.username,
                repo=repo_name,
                pr_number=int(pr_number)
            )
            
            assert self.validator.validate_pull_request_data(api_pr_data)
            assert api_pr_data['title'] == pr_title
            assert api_pr_data['head']['ref'] == branch_name
            assert api_pr_data['base']['ref'] == "main"
            
            logger.info(f"Pull request verified via API: {pr_title}")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_cross_platform_data_consistency(self, authenticated_page):
        """Test data consistency between API and UI"""
        logger.info("Testing cross-platform data consistency")
        
        # Create repository via API
        repo_name = self.test_data.generate_repository_name()
        repo_description = "Data consistency integration test"
        
        api_repo_data = self.api_client.create_repository(
            name=repo_name,
            description=repo_description,
            private=False,
            auto_init=True
        )
        
        try:
            # Create file via API
            filename = "consistency_test.md"
            content = self.test_data.generate_file_content(filename)
            
            self.api_client.create_file(
                owner=self.username,
                repo=repo_name,
                path=filename,
                content=content,
                message=f"Add {filename}"
            )
            
            # Create issue via API
            issue_title = "Data Consistency Test Issue"
            issue_body = "Testing data consistency between API and UI"
            
            api_issue_data = self.api_client.create_issue(
                owner=self.username,
                repo=repo_name,
                title=issue_title,
                body=issue_body
            )
            
            # Verify repository data consistency
            repo_page = RepositoryPage(authenticated_page)
            repo_page.navigate_to_repository(self.username, repo_name)
            
            ui_repo_title = repo_page.get_repository_title()
            ui_repo_description = repo_page.get_repository_description()
            
            assert ui_repo_title == api_repo_data['name']
            assert ui_repo_description == api_repo_data['description']
            
            # Verify file data consistency
            ui_files = repo_page.get_file_list()
            assert filename in ui_files
            
            # Verify issue data consistency
            issue_page = IssuePage(authenticated_page)
            issue_page.navigate_to_issues(self.username, repo_name)
            issue_page.navigate_to_issue(str(api_issue_data['number']))
            
            ui_issue_title = issue_page.get_issue_title()
            ui_issue_state = issue_page.get_issue_state()
            
            assert ui_issue_title == api_issue_data['title']
            assert ui_issue_state.lower() == api_issue_data['state']
            
            logger.info("Data consistency verified between API and UI")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    @pytest.mark.slow
    def test_comprehensive_integration_workflow(self, authenticated_page):
        """Test comprehensive integration workflow"""
        logger.info("Testing comprehensive integration workflow")
        
        repo_page = RepositoryPage(authenticated_page)
        issue_page = IssuePage(authenticated_page)
        pr_page = PullRequestPage(authenticated_page)
        
        # Create repository via API
        repo_name = self.test_data.generate_repository_name()
        api_repo_data = self.api_client.create_repository(
            name=repo_name,
            description="Comprehensive integration test repository",
            private=False,
            auto_init=True
        )
        
        try:
            # Create files via API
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
                logger.info(f"Created file via API: {filename}")
            
            # Create branches via API
            branches = ["feature/api-branch", "bugfix/api-fix"]
            
            for branch_name in branches:
                self.api_client.create_branch(
                    owner=self.username,
                    repo=repo_name,
                    branch_name=branch_name,
                    from_branch="main"
                )
                logger.info(f"Created branch via API: {branch_name}")
            
            # Create issues via API
            issues = []
            for i in range(2):
                issue_title = f"API Integration Issue {i+1}"
                issue_body = f"This is API integration issue number {i+1}"
                
                issue_data = self.api_client.create_issue(
                    owner=self.username,
                    repo=repo_name,
                    title=issue_title,
                    body=issue_body,
                    labels=["integration-test", f"api-issue-{i+1}"]
                )
                issues.append(issue_data)
                logger.info(f"Created issue via API: {issue_title}")
            
            # Create pull requests via API
            prs = []
            for i, branch_name in enumerate(branches):
                pr_title = f"API Integration PR {i+1} - {branch_name}"
                pr_body = f"This is API integration PR for {branch_name}"
                
                pr_data = self.api_client.create_pull_request(
                    owner=self.username,
                    repo=repo_name,
                    title=pr_title,
                    head=branch_name,
                    base="main",
                    body=pr_body
                )
                prs.append(pr_data)
                logger.info(f"Created PR via API: {pr_title}")
            
            # Verify everything via UI
            repo_page.navigate_to_repository(self.username, repo_name)
            
            # Verify repository stats
            ui_stats = repo_page.get_repository_stats()
            assert ui_stats['files'] >= len(files)
            assert ui_stats['branches'] >= len(branches) + 1  # +1 for main
            
            # Verify files
            ui_files = repo_page.get_file_list()
            for filename, _ in files:
                assert filename in ui_files
            
            # Verify branches
            ui_branches = repo_page.get_branch_list()
            for branch_name in branches:
                assert branch_name in ui_branches
            
            # Verify issues
            issue_page.navigate_to_issues(self.username, repo_name)
            ui_issues = issue_page.get_issue_list()
            assert len(ui_issues) == len(issues)
            
            # Verify pull requests
            pr_page.navigate_to_pull_requests(self.username, repo_name)
            ui_prs = pr_page.get_pr_list()
            assert len(ui_prs) == len(prs)
            
            # Add comments via UI and verify via API
            for i, issue in enumerate(issues):
                issue_page.navigate_to_issue(str(issue['number']))
                comment_text = f"UI comment on API created issue {i+1}"
                issue_page.add_comment(comment_text)
                
                # Verify comment via API (would need API method for getting comments)
                logger.info(f"Added comment to issue {issue['number']}")
            
            logger.info("Comprehensive integration workflow completed successfully")
        
        finally:
            # Clean up
            self.api_client.delete_repository(self.username, repo_name)
            logger.info(f"Cleaned up repository: {repo_name}")
