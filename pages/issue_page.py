"""
Issue Page Object for GitHub issue management
Handles issue creation, editing, commenting, and management
"""

from playwright.sync_api import Page, expect
from loguru import logger
from pages.base_page import BasePage
import config


class IssuePage(BasePage):
    """Issue page object for GitHub issue management"""
    
    def __init__(self, page: Page):
        super().__init__(page)
        
        # Issue list page locators
        self.new_issue_button = "[data-testid='new-issue-button']"
        self.issue_list_item = "[data-testid='issue-list-item']"
        self.issue_title_link = "[data-testid='issue-title-link']"
        self.issue_number = "[data-testid='issue-number']"
        self.issue_state = "[data-testid='issue-state']"
        self.issue_labels = "[data-testid='issue-labels']"
        self.issue_assignee = "[data-testid='issue-assignee']"
        
        # Issue creation form
        self.issue_title_input = "[data-testid='issue-title-input']"
        self.issue_body_textarea = "[data-testid='issue-body-textarea']"
        self.assignee_dropdown = "[data-testid='assignee-dropdown']"
        self.labels_dropdown = "[data-testid='labels-dropdown']"
        self.milestone_dropdown = "[data-testid='milestone-dropdown']"
        self.submit_issue_button = "[data-testid='submit-issue-button']"
        
        # Issue detail page locators
        self.issue_title_header = "[data-testid='issue-title-header']"
        self.issue_state_badge = "[data-testid='issue-state-badge']"
        self.issue_body_content = "[data-testid='issue-body-content']"
        self.issue_metadata = "[data-testid='issue-metadata']"
        
        # Issue actions
        self.edit_issue_button = "[data-testid='edit-issue-button']"
        self.close_issue_button = "[data-testid='close-issue-button']"
        self.reopen_issue_button = "[data-testid='reopen-issue-button']"
        self.delete_issue_button = "[data-testid='delete-issue-button']"
        
        # Comment section
        self.comment_textarea = "[data-testid='comment-textarea']"
        self.comment_button = "[data-testid='comment-button']"
        self.comment_list = "[data-testid='comment-list']"
        self.comment_item = "[data-testid='comment-item']"
        self.edit_comment_button = "[data-testid='edit-comment-button']"
        self.delete_comment_button = "[data-testid='delete-comment-button']"
        
        # Issue filters
        self.filter_open_issues = "[data-testid='filter-open-issues']"
        self.filter_closed_issues = "[data-testid='filter-closed-issues']"
        self.filter_all_issues = "[data-testid='filter-all-issues']"
        self.filter_by_author = "[data-testid='filter-by-author']"
        self.filter_by_label = "[data-testid='filter-by-label']"
        self.filter_by_assignee = "[data-testid='filter-by-assignee']"
        
        # Search and sort
        self.search_issues_input = "[data-testid='search-issues-input']"
        self.sort_dropdown = "[data-testid='sort-dropdown']"
        
        # Labels management
        self.create_label_button = "[data-testid='create-label-button']"
        self.label_name_input = "[data-testid='label-name-input']"
        self.label_color_input = "[data-testid='label-color-input']"
        self.label_description_input = "[data-testid='label-description-input']"
        self.create_label_submit_button = "[data-testid='create-label-submit-button']"
    
    def navigate_to_issues(self, owner: str, repo_name: str):
        """Navigate to repository issues page"""
        url = f"{config.GITHUB_BASE_URL}/{owner}/{repo_name}/issues"
        logger.info(f"Navigating to issues page: {url}")
        self.navigate(url)
        return self
    
    def click_new_issue(self):
        """Click new issue button"""
        self.click_element(self.new_issue_button)
        return self
    
    def create_issue(self, title: str, body: str = "", labels: list = None, 
                   assignees: list = None, milestone: str = None):
        """Create a new issue"""
        logger.info(f"Creating issue: {title}")
        
        # Click new issue button
        self.click_new_issue()
        
        # Fill issue details
        self.fill_text(self.issue_title_input, title)
        
        if body:
            self.fill_text(self.issue_body_textarea, body)
        
        # Set labels
        if labels:
            self.click_element(self.labels_dropdown)
            for label in labels:
                label_option = f"[data-testid='label-option-{label}']"
                self.click_element(label_option)
            # Close dropdown
            self.page.keyboard.press("Escape")
        
        # Set assignees
        if assignees:
            self.click_element(self.assignee_dropdown)
            for assignee in assignees:
                assignee_option = f"[data-testid='assignee-option-{assignee}']"
                self.click_element(assignee_option)
            # Close dropdown
            self.page.keyboard.press("Escape")
        
        # Set milestone
        if milestone:
            self.click_element(self.milestone_dropdown)
            milestone_option = f"[data-testid='milestone-option-{milestone}']"
            self.click_element(milestone_option)
        
        # Submit issue
        self.click_element(self.submit_issue_button)
        
        # Wait for issue to be created
        self.wait_for_url("**/issues/**", timeout=15000)
        logger.info(f"Issue '{title}' created successfully")
        return self
    
    def get_issue_number(self) -> str:
        """Get current issue number"""
        issue_number_element = self.page.locator(self.issue_number)
        if issue_number_element.is_visible():
            return issue_number_element.text_content().strip()
        return ""
    
    def get_issue_title(self) -> str:
        """Get current issue title"""
        return self.get_text(self.issue_title_header)
    
    def get_issue_body(self) -> str:
        """Get current issue body content"""
        return self.get_text(self.issue_body_content)
    
    def get_issue_state(self) -> str:
        """Get current issue state (open/closed)"""
        return self.get_text(self.issue_state_badge)
    
    def edit_issue(self, new_title: str = None, new_body: str = None, 
                  new_labels: list = None, new_assignees: list = None):
        """Edit an existing issue"""
        logger.info("Editing issue")
        
        # Click edit button
        self.click_element(self.edit_issue_button)
        
        # Update title
        if new_title:
            self.fill_text(self.issue_title_input, new_title)
        
        # Update body
        if new_body:
            self.fill_text(self.issue_body_textarea, new_body)
        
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
        self.click_element(self.submit_issue_button)
        
        logger.info("Issue updated successfully")
        return self
    
    def close_issue(self):
        """Close the current issue"""
        logger.info("Closing issue")
        self.click_element(self.close_issue_button)
        
        # Wait for state change
        self.wait_for_network_idle()
        logger.info("Issue closed successfully")
        return self
    
    def reopen_issue(self):
        """Reopen the current issue"""
        logger.info("Reopening issue")
        self.click_element(self.reopen_issue_button)
        
        # Wait for state change
        self.wait_for_network_idle()
        logger.info("Issue reopened successfully")
        return self
    
    def add_comment(self, comment_text: str):
        """Add a comment to the issue"""
        logger.info("Adding comment to issue")
        
        self.fill_text(self.comment_textarea, comment_text)
        self.click_element(self.comment_button)
        
        # Wait for comment to be added
        self.wait_for_network_idle()
        logger.info("Comment added successfully")
        return self
    
    def edit_comment(self, comment_index: int, new_text: str):
        """Edit a comment"""
        logger.info(f"Editing comment {comment_index}")
        
        # Click edit button for the comment
        comment_item = self.page.locator(self.comment_item).nth(comment_index)
        comment_item.locator(self.edit_comment_button).click()
        
        # Update comment text
        comment_textarea = comment_item.locator("[data-testid='comment-edit-textarea']")
        comment_textarea.fill(new_text)
        
        # Save changes
        save_button = comment_item.locator("[data-testid='save-comment-button']")
        save_button.click()
        
        logger.info(f"Comment {comment_index} updated successfully")
        return self
    
    def delete_comment(self, comment_index: int):
        """Delete a comment"""
        logger.info(f"Deleting comment {comment_index}")
        
        # Click delete button for the comment
        comment_item = self.page.locator(self.comment_item).nth(comment_index)
        comment_item.locator(self.delete_comment_button).click()
        
        # Confirm deletion
        confirm_button = "[data-testid='confirm-delete-comment-button']"
        self.click_element(confirm_button)
        
        logger.info(f"Comment {comment_index} deleted successfully")
        return self
    
    def get_comments(self) -> list:
        """Get all comments for the issue"""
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
    
    def filter_issues_by_state(self, state: str):
        """Filter issues by state (open/closed/all)"""
        logger.info(f"Filtering issues by state: {state}")
        
        if state == "open":
            self.click_element(self.filter_open_issues)
        elif state == "closed":
            self.click_element(self.filter_closed_issues)
        else:
            self.click_element(self.filter_all_issues)
        
        # Wait for filter to apply
        self.wait_for_network_idle()
        return self
    
    def filter_issues_by_label(self, label: str):
        """Filter issues by label"""
        logger.info(f"Filtering issues by label: {label}")
        
        self.click_element(self.filter_by_label)
        label_option = f"[data-testid='filter-label-option-{label}']"
        self.click_element(label_option)
        
        # Wait for filter to apply
        self.wait_for_network_idle()
        return self
    
    def filter_issues_by_assignee(self, assignee: str):
        """Filter issues by assignee"""
        logger.info(f"Filtering issues by assignee: {assignee}")
        
        self.click_element(self.filter_by_assignee)
        assignee_option = f"[data-testid='filter-assignee-option-{assignee}']"
        self.click_element(assignee_option)
        
        # Wait for filter to apply
        self.wait_for_network_idle()
        return self
    
    def search_issues(self, query: str):
        """Search issues"""
        logger.info(f"Searching issues: {query}")
        
        self.fill_text(self.search_issues_input, query)
        self.page.keyboard.press("Enter")
        
        # Wait for search results
        self.wait_for_network_idle()
        return self
    
    def sort_issues(self, sort_option: str):
        """Sort issues by different criteria"""
        logger.info(f"Sorting issues by: {sort_option}")
        
        self.click_element(self.sort_dropdown)
        sort_option_element = f"[data-testid='sort-option-{sort_option}']"
        self.click_element(sort_option_element)
        
        # Wait for sort to apply
        self.wait_for_network_idle()
        return self
    
    def get_issue_list(self) -> list:
        """Get list of issues on the current page"""
        issues = []
        issue_items = self.page.locator(self.issue_list_item)
        
        for i in range(issue_items.count()):
            issue_item = issue_items.nth(i)
            
            title_element = issue_item.locator(self.issue_title_link)
            number_element = issue_item.locator(self.issue_number)
            state_element = issue_item.locator(self.issue_state)
            
            issues.append({
                'title': title_element.text_content().strip(),
                'number': number_element.text_content().strip(),
                'state': state_element.text_content().strip(),
                'url': title_element.get_attribute('href')
            })
        
        return issues
    
    def navigate_to_issue(self, issue_number: str):
        """Navigate to a specific issue"""
        issue_link = f"[data-testid='issue-link-{issue_number}']"
        self.click_element(issue_link)
        
        # Wait for issue page to load
        self.wait_for_url(f"**/issues/{issue_number}**", timeout=10000)
        logger.info(f"Navigated to issue #{issue_number}")
        return self
    
    def create_label(self, name: str, color: str = "#000000", description: str = ""):
        """Create a new label"""
        logger.info(f"Creating label: {name}")
        
        # Navigate to labels page
        self.navigate(f"{self.get_current_url().split('/issues')[0]}/labels")
        
        # Click create label button
        self.click_element(self.create_label_button)
        
        # Fill label details
        self.fill_text(self.label_name_input, name)
        self.fill_text(self.label_color_input, color)
        
        if description:
            self.fill_text(self.label_description_input, description)
        
        # Create label
        self.click_element(self.create_label_submit_button)
        
        # Wait for label to be created
        self.wait_for_network_idle()
        logger.info(f"Label '{name}' created successfully")
        return self
    
    def get_issue_labels(self) -> list:
        """Get labels for the current issue"""
        labels = []
        label_elements = self.page.locator("[data-testid='issue-label']")
        
        for i in range(label_elements.count()):
            label_element = label_elements.nth(i)
            label_text = label_element.text_content()
            labels.append(label_text.strip())
        
        return labels
    
    def get_issue_assignees(self) -> list:
        """Get assignees for the current issue"""
        assignees = []
        assignee_elements = self.page.locator("[data-testid='issue-assignee']")
        
        for i in range(assignee_elements.count()):
            assignee_element = assignee_elements.nth(i)
            assignee_text = assignee_element.text_content()
            assignees.append(assignee_text.strip())
        
        return assignees
    
    def get_issue_metadata(self) -> dict:
        """Get issue metadata"""
        metadata = {}
        
        # Get issue number
        metadata['number'] = self.get_issue_number()
        
        # Get issue state
        metadata['state'] = self.get_issue_state()
        
        # Get labels
        metadata['labels'] = self.get_issue_labels()
        
        # Get assignees
        metadata['assignees'] = self.get_issue_assignees()
        
        # Get author and creation time
        metadata_element = self.page.locator(self.issue_metadata)
        if metadata_element.is_visible():
            metadata_text = metadata_element.text_content()
            metadata['raw_metadata'] = metadata_text.strip()
        
        return metadata
