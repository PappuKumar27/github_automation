"""
Pull Request Page Object for GitHub PR operations
Handles pull request creation, review, merging, and management
"""

from playwright.sync_api import Page, expect
from loguru import logger
from pages.base_page import BasePage
import config


class PullRequestPage(BasePage):
    """Pull request page object for GitHub PR operations"""
    
    def __init__(self, page: Page):
        super().__init__(page)
        
        # PR list page locators
        self.new_pull_request_button = "[data-testid='new-pull-request-button']"
        self.pr_list_item = "[data-testid='pr-list-item']"
        self.pr_title_link = "[data-testid='pr-title-link']"
        self.pr_number = "[data-testid='pr-number']"
        self.pr_state = "[data-testid='pr-state']"
        self.pr_labels = "[data-testid='pr-labels']"
        self.pr_assignee = "[data-testid='pr-assignee']"
        self.pr_review_status = "[data-testid='pr-review-status']"
        
        # PR creation form
        self.pr_title_input = "[data-testid='pr-title-input']"
        self.pr_body_textarea = "[data-testid='pr-body-textarea']"
        self.base_branch_dropdown = "[data-testid='base-branch-dropdown']"
        self.head_branch_dropdown = "[data-testid='head-branch-dropdown']"
        self.assignee_dropdown = "[data-testid='assignee-dropdown']"
        self.reviewer_dropdown = "[data-testid='reviewer-dropdown']"
        self.labels_dropdown = "[data-testid='labels-dropdown']"
        self.milestone_dropdown = "[data-testid='milestone-dropdown']"
        self.create_pr_button = "[data-testid='create-pr-button']"
        
        # PR detail page locators
        self.pr_title_header = "[data-testid='pr-title-header']"
        self.pr_state_badge = "[data-testid='pr-state-badge']"
        self.pr_body_content = "[data-testid='pr-body-content']"
        self.pr_metadata = "[data-testid='pr-metadata']"
        self.pr_commits_tab = "[data-testid='pr-commits-tab']"
        self.pr_files_tab = "[data-testid='pr-files-tab']"
        self.pr_checks_tab = "[data-testid='pr-checks-tab']"
        
        # PR actions
        self.edit_pr_button = "[data-testid='edit-pr-button']"
        self.close_pr_button = "[data-testid='close-pr-button']"
        self.reopen_pr_button = "[data-testid='reopen-pr-button']"
        self.merge_pr_button = "[data-testid='merge-pr-button']"
        self.squash_merge_button = "[data-testid='squash-merge-button']"
        self.rebase_merge_button = "[data-testid='rebase-merge-button']"
        
        # Merge options
        self.merge_method_dropdown = "[data-testid='merge-method-dropdown']"
        self.merge_commit_title_input = "[data-testid='merge-commit-title-input']"
        self.merge_commit_message_input = "[data-testid='merge-commit-message-input']"
        self.confirm_merge_button = "[data-testid='confirm-merge-button']"
        
        # Review section
        self.review_dropdown = "[data-testid='review-dropdown']"
        self.approve_button = "[data-testid='approve-button']"
        self.request_changes_button = "[data-testid='request-changes-button']"
        self.comment_button = "[data-testid='comment-button']"
        self.review_comment_textarea = "[data-testid='review-comment-textarea']"
        self.submit_review_button = "[data-testid='submit-review-button']"
        
        # Comment section
        self.comment_textarea = "[data-testid='comment-textarea']"
        self.comment_submit_button = "[data-testid='comment-submit-button']"
        self.comment_list = "[data-testid='comment-list']"
        self.comment_item = "[data-testid='comment-item']"
        self.edit_comment_button = "[data-testid='edit-comment-button']"
        self.delete_comment_button = "[data-testid='delete-comment-button']"
        
        # File review
        self.file_review_button = "[data-testid='file-review-button']"
        self.add_suggestion_button = "[data-testid='add-suggestion-button']"
        self.suggestion_textarea = "[data-testid='suggestion-textarea']"
        self.add_single_comment_button = "[data-testid='add-single-comment-button']"
        
        # PR filters
        self.filter_open_prs = "[data-testid='filter-open-prs']"
        self.filter_closed_prs = "[data-testid='filter-closed-prs']"
        self.filter_all_prs = "[data-testid='filter-all-prs']"
        self.filter_by_author = "[data-testid='filter-by-author']"
        self.filter_by_label = "[data-testid='filter-by-label']"
        self.filter_by_assignee = "[data-testid='filter-by-assignee']"
        self.filter_by_reviewer = "[data-testid='filter-by-reviewer']"
        
        # Search and sort
        self.search_prs_input = "[data-testid='search-prs-input']"
        self.sort_dropdown = "[data-testid='sort-dropdown']"
        
        # Status checks
        self.status_checks_section = "[data-testid='status-checks-section']"
        self.check_status = "[data-testid='check-status']"
        self.check_details_link = "[data-testid='check-details-link']"
    
    def navigate_to_pull_requests(self, owner: str, repo_name: str):
        """Navigate to repository pull requests page"""
        url = f"{config.GITHUB_BASE_URL}/{owner}/{repo_name}/pulls"
        logger.info(f"Navigating to pull requests page: {url}")
        self.navigate(url)
        return self
    
    def click_new_pull_request(self):
        """Click new pull request button"""
        self.click_element(self.new_pull_request_button)
        return self
    
    def create_pull_request(self, title: str, body: str = "", base_branch: str = "main", 
                          head_branch: str = None, labels: list = None, 
                          assignees: list = None, reviewers: list = None):
        """Create a new pull request"""
        logger.info(f"Creating pull request: {title}")
        
        # Click new PR button
        self.click_new_pull_request()
        
        # Fill PR details
        self.fill_text(self.pr_title_input, title)
        
        if body:
            self.fill_text(self.pr_body_textarea, body)
        
        # Set base branch
        self.click_element(self.base_branch_dropdown)
        base_option = f"[data-testid='branch-option-{base_branch}']"
        self.click_element(base_option)
        
        # Set head branch
        if head_branch:
            self.click_element(self.head_branch_dropdown)
            head_option = f"[data-testid='branch-option-{head_branch}']"
            self.click_element(head_option)
        
        # Set labels
        if labels:
            self.click_element(self.labels_dropdown)
            for label in labels:
                label_option = f"[data-testid='label-option-{label}']"
                self.click_element(label_option)
            self.page.keyboard.press("Escape")
        
        # Set assignees
        if assignees:
            self.click_element(self.assignee_dropdown)
            for assignee in assignees:
                assignee_option = f"[data-testid='assignee-option-{assignee}']"
                self.click_element(assignee_option)
            self.page.keyboard.press("Escape")
        
        # Set reviewers
        if reviewers:
            self.click_element(self.reviewer_dropdown)
            for reviewer in reviewers:
                reviewer_option = f"[data-testid='reviewer-option-{reviewer}']"
                self.click_element(reviewer_option)
            self.page.keyboard.press("Escape")
        
        # Create PR
        self.click_element(self.create_pr_button)
        
        # Wait for PR to be created
        self.wait_for_url("**/pull/**", timeout=15000)
        logger.info(f"Pull request '{title}' created successfully")
        return self
    
    def get_pr_number(self) -> str:
        """Get current PR number"""
        pr_number_element = self.page.locator(self.pr_number)
        if pr_number_element.is_visible():
            return pr_number_element.text_content().strip()
        return ""
    
    def get_pr_title(self) -> str:
        """Get current PR title"""
        return self.get_text(self.pr_title_header)
    
    def get_pr_body(self) -> str:
        """Get current PR body content"""
        return self.get_text(self.pr_body_content)
    
    def get_pr_state(self) -> str:
        """Get current PR state (open/closed/merged)"""
        return self.get_text(self.pr_state_badge)
    
    def edit_pull_request(self, new_title: str = None, new_body: str = None, 
                         new_labels: list = None, new_assignees: list = None):
        """Edit an existing pull request"""
        logger.info("Editing pull request")
        
        # Click edit button
        self.click_element(self.edit_pr_button)
        
        # Update title
        if new_title:
            self.fill_text(self.pr_title_input, new_title)
        
        # Update body
        if new_body:
            self.fill_text(self.pr_body_textarea, new_body)
        
        # Update labels
        if new_labels:
            # Clear existing labels
            existing_labels = self.page.locator("[data-testid='selected-label']")
            for i in range(existing_labels.count()):
                existing_labels.nth(i).locator("[data-testid='remove-label']").click()
            
            # Add new labels
            self.click_element(self.labels_dropdown)
            for label in new_labels:
                label_option = f"[data-testid='label-option-{label}']"
                self.click_element(label_option)
            self.page.keyboard.press("Escape")
        
        # Update assignees
        if new_assignees:
            # Clear existing assignees
            existing_assignees = self.page.locator("[data-testid='selected-assignee']")
            for i in range(existing_assignees.count()):
                existing_assignees.nth(i).locator("[data-testid='remove-assignee']").click()
            
            # Add new assignees
            self.click_element(self.assignee_dropdown)
            for assignee in new_assignees:
                assignee_option = f"[data-testid='assignee-option-{assignee}']"
                self.click_element(assignee_option)
            self.page.keyboard.press("Escape")
        
        # Save changes
        self.click_element(self.create_pr_button)
        
        logger.info("Pull request updated successfully")
        return self
    
    def close_pull_request(self):
        """Close the current pull request"""
        logger.info("Closing pull request")
        self.click_element(self.close_pr_button)
        
        # Wait for state change
        self.wait_for_network_idle()
        logger.info("Pull request closed successfully")
        return self
    
    def reopen_pull_request(self):
        """Reopen the current pull request"""
        logger.info("Reopening pull request")
        self.click_element(self.reopen_pr_button)
        
        # Wait for state change
        self.wait_for_network_idle()
        logger.info("Pull request reopened successfully")
        return self
    
    def merge_pull_request(self, merge_method: str = "merge", 
                          commit_title: str = None, commit_message: str = None):
        """Merge the pull request"""
        logger.info(f"Merging pull request with method: {merge_method}")
        
        # Click merge button
        self.click_element(self.merge_pr_button)
        
        # Select merge method
        self.click_element(self.merge_method_dropdown)
        method_option = f"[data-testid='merge-method-{merge_method}']"
        self.click_element(method_option)
        
        # Set commit title and message
        if commit_title:
            self.fill_text(self.merge_commit_title_input, commit_title)
        
        if commit_message:
            self.fill_text(self.merge_commit_message_input, commit_message)
        
        # Confirm merge
        self.click_element(self.confirm_merge_button)
        
        # Wait for merge to complete
        self.wait_for_network_idle()
        logger.info("Pull request merged successfully")
        return self
    
    def approve_pull_request(self, comment: str = ""):
        """Approve the pull request"""
        logger.info("Approving pull request")
        
        # Click review dropdown
        self.click_element(self.review_dropdown)
        
        # Click approve button
        self.click_element(self.approve_button)
        
        # Add comment if provided
        if comment:
            self.fill_text(self.review_comment_textarea, comment)
        
        # Submit review
        self.click_element(self.submit_review_button)
        
        # Wait for review to be submitted
        self.wait_for_network_idle()
        logger.info("Pull request approved successfully")
        return self
    
    def request_changes(self, comment: str):
        """Request changes on the pull request"""
        logger.info("Requesting changes on pull request")
        
        # Click review dropdown
        self.click_element(self.review_dropdown)
        
        # Click request changes button
        self.click_element(self.request_changes_button)
        
        # Add comment
        self.fill_text(self.review_comment_textarea, comment)
        
        # Submit review
        self.click_element(self.submit_review_button)
        
        # Wait for review to be submitted
        self.wait_for_network_idle()
        logger.info("Changes requested successfully")
        return self
    
    def add_review_comment(self, comment: str):
        """Add a general review comment"""
        logger.info("Adding review comment")
        
        # Click review dropdown
        self.click_element(self.review_dropdown)
        
        # Click comment button
        self.click_element(self.comment_button)
        
        # Add comment
        self.fill_text(self.review_comment_textarea, comment)
        
        # Submit review
        self.click_element(self.submit_review_button)
        
        # Wait for review to be submitted
        self.wait_for_network_idle()
        logger.info("Review comment added successfully")
        return self
    
    def add_file_comment(self, file_path: str, line_number: int, comment: str):
        """Add a comment on a specific file line"""
        logger.info(f"Adding file comment on {file_path}:{line_number}")
        
        # Navigate to files tab
        self.click_element(self.pr_files_tab)
        
        # Find the file and line
        file_element = f"[data-testid='file-{file_path}']"
        self.click_element(file_element)
        
        # Click on the line number
        line_element = f"[data-testid='line-{line_number}']"
        self.click_element(line_element)
        
        # Add comment
        self.fill_text(self.comment_textarea, comment)
        self.click_element(self.comment_submit_button)
        
        logger.info(f"File comment added on {file_path}:{line_number}")
        return self
    
    def add_suggestion(self, file_path: str, line_number: int, suggestion: str):
        """Add a suggestion for a specific line"""
        logger.info(f"Adding suggestion on {file_path}:{line_number}")
        
        # Navigate to files tab
        self.click_element(self.pr_files_tab)
        
        # Find the file and line
        file_element = f"[data-testid='file-{file_path}']"
        self.click_element(file_element)
        
        # Click on the line number
        line_element = f"[data-testid='line-{line_number}']"
        self.click_element(line_element)
        
        # Click add suggestion button
        self.click_element(self.add_suggestion_button)
        
        # Add suggestion
        self.fill_text(self.suggestion_textarea, suggestion)
        self.click_element(self.add_single_comment_button)
        
        logger.info(f"Suggestion added on {file_path}:{line_number}")
        return self
    
    def add_comment(self, comment_text: str):
        """Add a general comment to the PR"""
        logger.info("Adding comment to pull request")
        
        self.fill_text(self.comment_textarea, comment_text)
        self.click_element(self.comment_submit_button)
        
        # Wait for comment to be added
        self.wait_for_network_idle()
        logger.info("Comment added successfully")
        return self
    
    def get_comments(self) -> list:
        """Get all comments for the PR"""
        comments = []
        comment_items = self.page.locator(self.comment_item)
        
        for i in range(comment_items.count()):
            comment_item = comment_items.nth(i)
            comment_text = comment_item.locator("[data-testid='comment-text']").text_content()
            comment_author = comment_item.locator("[data-testid='comment-author']").text_content()
            comment_time = comment_item.locator("[data-testid='comment-time']").text_content()
            
            comments.append({
                'text': comment_text.strip(),
                'author': comment_author.strip(),
                'time': comment_time.strip()
            })
        
        return comments
    
    def get_review_status(self) -> dict:
        """Get PR review status"""
        status = {}
        
        # Get review status badge
        review_status_element = self.page.locator(self.pr_review_status)
        if review_status_element.is_visible():
            status['overall'] = review_status_element.text_content().strip()
        
        # Get individual review statuses
        review_items = self.page.locator("[data-testid='review-item']")
        reviews = []
        
        for i in range(review_items.count()):
            review_item = review_items.nth(i)
            reviewer = review_item.locator("[data-testid='reviewer']").text_content()
            review_state = review_item.locator("[data-testid='review-state']").text_content()
            
            reviews.append({
                'reviewer': reviewer.strip(),
                'state': review_state.strip()
            })
        
        status['reviews'] = reviews
        return status
    
    def get_status_checks(self) -> list:
        """Get status checks for the PR"""
        checks = []
        
        if self.is_element_visible(self.status_checks_section):
            check_items = self.page.locator("[data-testid='check-item']")
            
            for i in range(check_items.count()):
                check_item = check_items.nth(i)
                check_name = check_item.locator("[data-testid='check-name']").text_content()
                check_status = check_item.locator("[data-testid='check-status']").text_content()
                
                checks.append({
                    'name': check_name.strip(),
                    'status': check_status.strip()
                })
        
        return checks
    
    def filter_prs_by_state(self, state: str):
        """Filter PRs by state (open/closed/all)"""
        logger.info(f"Filtering PRs by state: {state}")
        
        if state == "open":
            self.click_element(self.filter_open_prs)
        elif state == "closed":
            self.click_element(self.filter_closed_prs)
        else:
            self.click_element(self.filter_all_prs)
        
        # Wait for filter to apply
        self.wait_for_network_idle()
        return self
    
    def filter_prs_by_label(self, label: str):
        """Filter PRs by label"""
        logger.info(f"Filtering PRs by label: {label}")
        
        self.click_element(self.filter_by_label)
        label_option = f"[data-testid='filter-label-option-{label}']"
        self.click_element(label_option)
        
        # Wait for filter to apply
        self.wait_for_network_idle()
        return self
    
    def filter_prs_by_reviewer(self, reviewer: str):
        """Filter PRs by reviewer"""
        logger.info(f"Filtering PRs by reviewer: {reviewer}")
        
        self.click_element(self.filter_by_reviewer)
        reviewer_option = f"[data-testid='filter-reviewer-option-{reviewer}']"
        self.click_element(reviewer_option)
        
        # Wait for filter to apply
        self.wait_for_network_idle()
        return self
    
    def search_prs(self, query: str):
        """Search pull requests"""
        logger.info(f"Searching PRs: {query}")
        
        self.fill_text(self.search_prs_input, query)
        self.page.keyboard.press("Enter")
        
        # Wait for search results
        self.wait_for_network_idle()
        return self
    
    def get_pr_list(self) -> list:
        """Get list of PRs on the current page"""
        prs = []
        pr_items = self.page.locator(self.pr_list_item)
        
        for i in range(pr_items.count()):
            pr_item = pr_items.nth(i)
            
            title_element = pr_item.locator(self.pr_title_link)
            number_element = pr_item.locator(self.pr_number)
            state_element = pr_item.locator(self.pr_state)
            
            prs.append({
                'title': title_element.text_content().strip(),
                'number': number_element.text_content().strip(),
                'state': state_element.text_content().strip(),
                'url': title_element.get_attribute('href')
            })
        
        return prs
    
    def navigate_to_pr(self, pr_number: str):
        """Navigate to a specific pull request"""
        pr_link = f"[data-testid='pr-link-{pr_number}']"
        self.click_element(pr_link)
        
        # Wait for PR page to load
        self.wait_for_url(f"**/pull/{pr_number}**", timeout=10000)
        logger.info(f"Navigated to PR #{pr_number}")
        return self
    
    def get_pr_metadata(self) -> dict:
        """Get PR metadata"""
        metadata = {}
        
        # Get PR number
        metadata['number'] = self.get_pr_number()
        
        # Get PR state
        metadata['state'] = self.get_pr_state()
        
        # Get review status
        metadata['review_status'] = self.get_review_status()
        
        # Get status checks
        metadata['status_checks'] = self.get_status_checks()
        
        # Get author and creation time
        metadata_element = self.page.locator(self.pr_metadata)
        if metadata_element.is_visible():
            metadata_text = metadata_element.text_content()
            metadata['raw_metadata'] = metadata_text.strip()
        
        return metadata
