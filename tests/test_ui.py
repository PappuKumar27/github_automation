"""
UI Test Suite for GitHub Web Interface
Tests GitHub web interface functionality using Playwright
"""

import pytest
from loguru import logger
from pages.login_page import LoginPage
from pages.repository_page import RepositoryPage
from pages.issue_page import IssuePage
from pages.pull_request_page import PullRequestPage
from utils.test_helpers import TestDataGenerator
import config


@pytest.mark.ui
class TestGitHubUI:
    """Test suite for GitHub UI operations"""
    
    @pytest.fixture(autouse=True)
    def setup_ui_tests(self):
        """Setup for UI tests"""
        self.test_data = TestDataGenerator()
        logger.info("Setting up UI tests")
    
    def test_login_functionality(self, page):
        """Test GitHub login functionality"""
        logger.info("Testing login functionality")
        
        login_page = LoginPage(page)
        
        # Navigate to login page
        login_page.navigate()
        
        # Verify login page elements
        assert login_page.is_element_visible(login_page.username_input)
        assert login_page.is_element_visible(login_page.password_input)
        assert login_page.is_element_visible(login_page.signin_button)
        
        logger.info("Login page elements verified")
    
    def test_login_with_invalid_credentials(self, page):
        """Test login with invalid credentials"""
        logger.info("Testing login with invalid credentials")
        
        login_page = LoginPage(page)
        login_page.navigate()
        
        # Attempt login with invalid credentials
        error_message = login_page.login_with_invalid_credentials(
            username="invalid_user",
            password="invalid_password"
        )
        
        # Verify error message is displayed
        assert error_message != ""
        assert "incorrect" in error_message.lower() or "invalid" in error_message.lower()
        
        logger.info(f"Invalid login error message: {error_message}")
    
    def test_successful_login(self, authenticated_page):
        """Test successful login"""
        logger.info("Testing successful login")
        
        # Verify we're logged in by checking for user menu
        login_page = LoginPage(authenticated_page)
        assert login_page.is_logged_in()
        
        # Verify we're on dashboard or user page
        current_url = authenticated_page.url
        assert "dashboard" in current_url or "github.com" in current_url
        
        logger.info("Successful login verified")
    
    def test_repository_creation(self, authenticated_page):
        """Test repository creation through UI"""
        logger.info("Testing repository creation")
        
        repo_page = RepositoryPage(authenticated_page)
        
        # Generate test repository name
        repo_name = self.test_data.generate_repository_name()
        repo_description = "Test repository created via UI automation"
        
        # Create repository
        repo_page.create_repository(
            name=repo_name,
            description=repo_description,
            private=False,
            add_readme=True
        )
        
        # Verify repository was created
        assert repo_page.get_repository_title() == repo_name
        assert repo_page.get_repository_description() == repo_description
        
        logger.info(f"Repository created successfully: {repo_name}")
        
        # Clean up - delete repository
        repo_page.delete_repository(repo_name)
        logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_file_operations(self, authenticated_page):
        """Test file creation, editing, and deletion"""
        logger.info("Testing file operations")
        
        repo_page = RepositoryPage(authenticated_page)
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        repo_page.create_repository(
            name=repo_name,
            description="Test repository for file operations",
            private=False,
            add_readme=True
        )
        
        try:
            # Create a new file
            filename = "test_file.md"
            content = self.test_data.generate_file_content(filename)
            
            repo_page.create_new_file(
                filename=filename,
                content=content,
                commit_message=f"Add {filename}"
            )
            
            # Verify file was created
            files = repo_page.get_file_list()
            assert filename in files
            
            logger.info(f"File created: {filename}")
            
            # Edit the file
            new_content = content + "\n\n## Updated\nThis file has been updated."
            repo_page.edit_file(
                filename=filename,
                new_content=new_content,
                commit_message=f"Update {filename}"
            )
            
            logger.info(f"File updated: {filename}")
            
            # Delete the file
            repo_page.delete_file(
                filename=filename,
                commit_message=f"Delete {filename}"
            )
            
            # Verify file was deleted
            files_after_delete = repo_page.get_file_list()
            assert filename not in files_after_delete
            
            logger.info(f"File deleted: {filename}")
        
        finally:
            # Clean up repository
            repo_page.delete_repository(repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_branch_operations(self, authenticated_page):
        """Test branch creation and switching"""
        logger.info("Testing branch operations")
        
        repo_page = RepositoryPage(authenticated_page)
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        repo_page.create_repository(
            name=repo_name,
            description="Test repository for branch operations",
            private=False,
            add_readme=True
        )
        
        try:
            # Create a new branch
            branch_name = "feature/test-branch"
            repo_page.create_branch(branch_name)
            
            # Verify branch was created
            branches = repo_page.get_branch_list()
            assert branch_name in branches
            
            logger.info(f"Branch created: {branch_name}")
            
            # Switch back to main branch
            repo_page.switch_branch("main")
            
            # Verify we're on main branch
            current_branch = repo_page.get_current_branch()
            assert current_branch == "main"
            
            logger.info("Switched back to main branch")
        
        finally:
            # Clean up repository
            repo_page.delete_repository(repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_issue_creation_and_management(self, authenticated_page):
        """Test issue creation and management"""
        logger.info("Testing issue creation and management")
        
        repo_page = RepositoryPage(authenticated_page)
        issue_page = IssuePage(authenticated_page)
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        repo_page.create_repository(
            name=repo_name,
            description="Test repository for issue operations",
            private=False,
            add_readme=True
        )
        
        try:
            # Navigate to issues
            issue_page.navigate_to_issues(config.TEST_USERNAME, repo_name)
            
            # Create an issue
            issue_title = self.test_data.generate_issue_title()
            issue_body = self.test_data.generate_issue_body()
            
            issue_page.create_issue(
                title=issue_title,
                body=issue_body,
                labels=["bug", "test"]
            )
            
            # Verify issue was created
            assert issue_page.get_issue_title() == issue_title
            assert issue_page.get_issue_state() == "Open"
            
            logger.info(f"Issue created: {issue_title}")
            
            # Add a comment
            comment_text = "This is a test comment added via automation"
            issue_page.add_comment(comment_text)
            
            # Verify comment was added
            comments = issue_page.get_comments()
            assert len(comments) > 0
            assert any(comment_text in comment['text'] for comment in comments)
            
            logger.info("Comment added successfully")
            
            # Close the issue
            issue_page.close_issue()
            
            # Verify issue was closed
            assert issue_page.get_issue_state() == "Closed"
            
            logger.info("Issue closed successfully")
        
        finally:
            # Clean up repository
            repo_page.delete_repository(repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_pull_request_creation(self, authenticated_page):
        """Test pull request creation"""
        logger.info("Testing pull request creation")
        
        repo_page = RepositoryPage(authenticated_page)
        pr_page = PullRequestPage(authenticated_page)
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        repo_page.create_repository(
            name=repo_name,
            description="Test repository for PR operations",
            private=False,
            add_readme=True
        )
        
        try:
            # Create a branch
            branch_name = "feature/test-pr"
            repo_page.create_branch(branch_name)
            
            # Create a file in the branch
            filename = "pr_test.md"
            content = self.test_data.generate_file_content(filename)
            
            repo_page.create_new_file(
                filename=filename,
                content=content,
                commit_message=f"Add {filename} for PR test"
            )
            
            # Navigate to pull requests
            pr_page.navigate_to_pull_requests(config.TEST_USERNAME, repo_name)
            
            # Create a pull request
            pr_title = self.test_data.generate_pull_request_title()
            pr_body = self.test_data.generate_pull_request_body()
            
            pr_page.create_pull_request(
                title=pr_title,
                body=pr_body,
                base_branch="main",
                head_branch=branch_name
            )
            
            # Verify PR was created
            assert pr_page.get_pr_title() == pr_title
            assert pr_page.get_pr_state() == "Open"
            
            logger.info(f"Pull request created: {pr_title}")
            
            # Add a comment to the PR
            comment_text = "This is a test comment on the PR"
            pr_page.add_comment(comment_text)
            
            # Verify comment was added
            comments = pr_page.get_comments()
            assert len(comments) > 0
            assert any(comment_text in comment['text'] for comment in comments)
            
            logger.info("PR comment added successfully")
        
        finally:
            # Clean up repository
            repo_page.delete_repository(repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_repository_navigation(self, authenticated_page):
        """Test repository navigation and tabs"""
        logger.info("Testing repository navigation")
        
        repo_page = RepositoryPage(authenticated_page)
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        repo_page.create_repository(
            name=repo_name,
            description="Test repository for navigation",
            private=False,
            add_readme=True
        )
        
        try:
            # Test navigation to different tabs
            repo_page.click_code_tab()
            assert "code" in authenticated_page.url or repo_name in authenticated_page.url
            
            repo_page.click_issues_tab()
            assert "issues" in authenticated_page.url
            
            repo_page.click_pull_requests_tab()
            assert "pulls" in authenticated_page.url
            
            repo_page.click_actions_tab()
            assert "actions" in authenticated_page.url
            
            repo_page.click_insights_tab()
            assert "insights" in authenticated_page.url
            
            logger.info("Repository navigation tested successfully")
        
        finally:
            # Clean up repository
            repo_page.delete_repository(repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_repository_search(self, authenticated_page):
        """Test repository search functionality"""
        logger.info("Testing repository search")
        
        repo_page = RepositoryPage(authenticated_page)
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        repo_page.create_repository(
            name=repo_name,
            description="Test repository for search",
            private=False,
            add_readme=True
        )
        
        try:
            # Create a file with specific content
            filename = "search_test.md"
            content = "# Search Test\n\nThis file contains the word 'automation' for testing search functionality."
            
            repo_page.create_new_file(
                filename=filename,
                content=content,
                commit_message=f"Add {filename}"
            )
            
            # Search for the word 'automation'
            repo_page.search_in_repository("automation")
            
            # Get search results
            results = repo_page.get_search_results()
            assert len(results) > 0
            assert any("automation" in result.lower() for result in results)
            
            logger.info("Repository search tested successfully")
        
        finally:
            # Clean up repository
            repo_page.delete_repository(repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    def test_repository_settings(self, authenticated_page):
        """Test repository settings access"""
        logger.info("Testing repository settings")
        
        repo_page = RepositoryPage(authenticated_page)
        
        # Create a test repository
        repo_name = self.test_data.generate_repository_name()
        repo_page.create_repository(
            name=repo_name,
            description="Test repository for settings",
            private=False,
            add_readme=True
        )
        
        try:
            # Navigate to settings
            repo_page.navigate_to_settings()
            
            # Verify we're on settings page
            assert "settings" in authenticated_page.url
            
            logger.info("Repository settings accessed successfully")
        
        finally:
            # Clean up repository
            repo_page.delete_repository(repo_name)
            logger.info(f"Repository cleaned up: {repo_name}")
    
    @pytest.mark.slow
    def test_comprehensive_ui_workflow(self, authenticated_page):
        """Test comprehensive UI workflow"""
        logger.info("Testing comprehensive UI workflow")
        
        repo_page = RepositoryPage(authenticated_page)
        issue_page = IssuePage(authenticated_page)
        pr_page = PullRequestPage(authenticated_page)
        
        # Create repository
        repo_name = self.test_data.generate_repository_name()
        repo_page.create_repository(
            name=repo_name,
            description="Comprehensive UI test repository",
            private=False,
            add_readme=True
        )
        
        try:
            # Create multiple files
            files = [
                ("README.md", self.test_data.generate_file_content("README.md")),
                ("test.py", self.test_data.generate_file_content("test.py")),
                ("config.json", self.test_data.generate_file_content("config.json"))
            ]
            
            for filename, content in files:
                repo_page.create_new_file(
                    filename=filename,
                    content=content,
                    commit_message=f"Add {filename}"
                )
                logger.info(f"Created file: {filename}")
            
            # Create branches
            branches = ["feature/new-feature", "bugfix/fix-issue"]
            
            for branch_name in branches:
                repo_page.create_branch(branch_name)
                logger.info(f"Created branch: {branch_name}")
            
            # Create issues
            issue_page.navigate_to_issues(config.TEST_USERNAME, repo_name)
            
            for i in range(2):
                issue_title = f"UI Test Issue {i+1}"
                issue_body = f"This is UI test issue number {i+1}"
                
                issue_page.create_issue(
                    title=issue_title,
                    body=issue_body,
                    labels=["ui-test", f"priority-{i+1}"]
                )
                logger.info(f"Created issue: {issue_title}")
            
            # Create pull requests
            pr_page.navigate_to_pull_requests(config.TEST_USERNAME, repo_name)
            
            for i, branch_name in enumerate(branches):
                pr_title = f"UI Test PR {i+1} - {branch_name}"
                pr_body = f"This is UI test PR for {branch_name}"
                
                pr_page.create_pull_request(
                    title=pr_title,
                    body=pr_body,
                    base_branch="main",
                    head_branch=branch_name
                )
                logger.info(f"Created PR: {pr_title}")
            
            # Verify repository stats
            stats = repo_page.get_repository_stats()
            assert stats['files'] >= len(files)
            assert stats['branches'] >= len(branches) + 1  # +1 for main
            
            logger.info("Comprehensive UI workflow test completed successfully")
        
        finally:
            # Clean up repository
            repo_page.delete_repository(repo_name)
            logger.info(f"Cleaned up repository: {repo_name}")
    
    def test_logout_functionality(self, authenticated_page):
        """Test logout functionality"""
        logger.info("Testing logout functionality")
        
        login_page = LoginPage(authenticated_page)
        
        # Verify we're logged in
        assert login_page.is_logged_in()
        
        # Perform logout
        login_page.logout()
        
        # Verify we're logged out
        assert not login_page.is_logged_in()
        
        logger.info("Logout functionality tested successfully")
