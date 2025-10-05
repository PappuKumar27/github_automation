"""
Repository Page Object for GitHub repository operations
Handles repository creation, management, and navigation
"""

from playwright.sync_api import Page, expect
from loguru import logger
from pages.base_page import BasePage
import config


class RepositoryPage(BasePage):
    """Repository page object for GitHub repository operations"""
    
    def __init__(self, page: Page):
        super().__init__(page)
        
        # Locators
        self.new_repository_button = "[data-testid='new-repository']"
        self.repository_name_input = "#repository_name"
        self.repository_description_input = "#repository_description"
        self.private_repository_checkbox = "#repository_visibility_private"
        self.public_repository_checkbox = "#repository_visibility_public"
        self.add_readme_checkbox = "#repository_auto_init"
        self.create_repository_button = "[data-testid='create-repository-button']"
        
        # Repository page locators
        self.repository_title = ".repository-content .f4"
        self.repository_description = ".repository-content .f4 + p"
        self.code_tab = "#code-tab"
        self.issues_tab = "#issues-tab"
        self.pull_requests_tab = "#pull-requests-tab"
        self.actions_tab = "#actions-tab"
        self.projects_tab = "#projects-tab"
        self.security_tab = "#security-tab"
        self.insights_tab = "#insights-tab"
        self.settings_tab = "#settings-tab"
        
        # File operations
        self.add_file_button = "[data-testid='add-file-button']"
        self.create_new_file_button = "[data-testid='create-new-file-button']"
        self.upload_files_button = "[data-testid='upload-files-button']"
        self.file_name_input = "[data-testid='file-name-input']"
        self.file_content_textarea = "[data-testid='file-content-textarea']"
        self.commit_message_input = "[data-testid='commit-message-input']"
        self.commit_button = "[data-testid='commit-button']"
        
        # Repository settings
        self.repository_settings_button = "[data-testid='repository-settings-button']"
        self.delete_repository_button = "[data-testid='delete-repository-button']"
        self.delete_confirmation_input = "[data-testid='delete-confirmation-input']"
        self.confirm_delete_button = "[data-testid='confirm-delete-button']"
        
        # Branch operations
        self.branch_selector = "[data-testid='branch-selector']"
        self.new_branch_button = "[data-testid='new-branch-button']"
        self.branch_name_input = "[data-testid='branch-name-input']"
        self.create_branch_button = "[data-testid='create-branch-button']"
        
        # Clone operations
        self.clone_button = "[data-testid='clone-button']"
        self.clone_url_input = "[data-testid='clone-url-input']"
        self.copy_clone_url_button = "[data-testid='copy-clone-url-button']"
    
    def navigate_to_new_repository(self):
        """Navigate to new repository creation page"""
        logger.info("Navigating to new repository page")
        self.navigate(f"{config.GITHUB_BASE_URL}/new")
        return self
    
    def create_repository(self, name: str, description: str = "", private: bool = False, 
                        add_readme: bool = True):
        """Create a new repository"""
        logger.info(f"Creating repository: {name}")
        
        # Navigate to new repository page
        self.navigate_to_new_repository()
        
        # Fill repository details
        self.fill_text(self.repository_name_input, name)
        
        if description:
            self.fill_text(self.repository_description_input, description)
        
        # Set visibility
        if private:
            self.click_element(self.private_repository_checkbox)
        else:
            self.click_element(self.public_repository_checkbox)
        
        # Set readme option
        if add_readme:
            if not self.page.locator(self.add_readme_checkbox).is_checked():
                self.click_element(self.add_readme_checkbox)
        else:
            if self.page.locator(self.add_readme_checkbox).is_checked():
                self.click_element(self.add_readme_checkbox)
        
        # Create repository
        self.click_element(self.create_repository_button)
        
        # Wait for repository to be created
        self.wait_for_url(f"**/{name}**", timeout=30000)
        logger.info(f"Repository '{name}' created successfully")
        return self
    
    def navigate_to_repository(self, owner: str, repo_name: str):
        """Navigate to a specific repository"""
        url = f"{config.GITHUB_BASE_URL}/{owner}/{repo_name}"
        logger.info(f"Navigating to repository: {url}")
        self.navigate(url)
        return self
    
    def get_repository_title(self) -> str:
        """Get repository title"""
        return self.get_text(self.repository_title)
    
    def get_repository_description(self) -> str:
        """Get repository description"""
        if self.is_element_visible(self.repository_description):
            return self.get_text(self.repository_description)
        return ""
    
    def click_code_tab(self):
        """Click on Code tab"""
        self.click_element(self.code_tab)
        return self
    
    def click_issues_tab(self):
        """Click on Issues tab"""
        self.click_element(self.issues_tab)
        return self
    
    def click_pull_requests_tab(self):
        """Click on Pull requests tab"""
        self.click_element(self.pull_requests_tab)
        return self
    
    def click_actions_tab(self):
        """Click on Actions tab"""
        self.click_element(self.actions_tab)
        return self
    
    def click_projects_tab(self):
        """Click on Projects tab"""
        self.click_element(self.projects_tab)
        return self
    
    def click_security_tab(self):
        """Click on Security tab"""
        self.click_element(self.security_tab)
        return self
    
    def click_insights_tab(self):
        """Click on Insights tab"""
        self.click_element(self.insights_tab)
        return self
    
    def click_settings_tab(self):
        """Click on Settings tab"""
        self.click_element(self.settings_tab)
        return self
    
    def create_new_file(self, filename: str, content: str, commit_message: str = None):
        """Create a new file in the repository"""
        logger.info(f"Creating new file: {filename}")
        
        # Click add file button
        self.click_element(self.add_file_button)
        
        # Click create new file
        self.click_element(self.create_new_file_button)
        
        # Fill file details
        self.fill_text(self.file_name_input, filename)
        self.fill_text(self.file_content_textarea, content)
        
        # Set commit message
        if commit_message:
            self.fill_text(self.commit_message_input, commit_message)
        else:
            self.fill_text(self.commit_message_input, f"Add {filename}")
        
        # Commit the file
        self.click_element(self.commit_button)
        
        # Wait for file to be created
        self.wait_for_url(f"**/{filename}**", timeout=15000)
        logger.info(f"File '{filename}' created successfully")
        return self
    
    def edit_file(self, filename: str, new_content: str, commit_message: str = None):
        """Edit an existing file"""
        logger.info(f"Editing file: {filename}")
        
        # Navigate to the file
        self.navigate(f"{self.get_current_url()}/{filename}")
        
        # Click edit button (pencil icon)
        edit_button = f"[data-testid='edit-file-button']"
        self.click_element(edit_button)
        
        # Update content
        self.fill_text(self.file_content_textarea, new_content)
        
        # Set commit message
        if commit_message:
            self.fill_text(self.commit_message_input, commit_message)
        else:
            self.fill_text(self.commit_message_input, f"Update {filename}")
        
        # Commit changes
        self.click_element(self.commit_button)
        
        logger.info(f"File '{filename}' updated successfully")
        return self
    
    def delete_file(self, filename: str, commit_message: str = None):
        """Delete a file from the repository"""
        logger.info(f"Deleting file: {filename}")
        
        # Navigate to the file
        self.navigate(f"{self.get_current_url()}/{filename}")
        
        # Click delete button (trash icon)
        delete_button = f"[data-testid='delete-file-button']"
        self.click_element(delete_button)
        
        # Set commit message
        if commit_message:
            self.fill_text(self.commit_message_input, commit_message)
        else:
            self.fill_text(self.commit_message_input, f"Delete {filename}")
        
        # Confirm deletion
        confirm_delete_button = f"[data-testid='confirm-delete-button']"
        self.click_element(confirm_delete_button)
        
        logger.info(f"File '{filename}' deleted successfully")
        return self
    
    def create_branch(self, branch_name: str, from_branch: str = "main"):
        """Create a new branch"""
        logger.info(f"Creating branch: {branch_name} from {from_branch}")
        
        # Click branch selector
        self.click_element(self.branch_selector)
        
        # Click new branch button
        self.click_element(self.new_branch_button)
        
        # Fill branch name
        self.fill_text(self.branch_name_input, branch_name)
        
        # Create branch
        self.click_element(self.create_branch_button)
        
        # Wait for branch to be created
        self.wait_for_url(f"**/{branch_name}**", timeout=10000)
        logger.info(f"Branch '{branch_name}' created successfully")
        return self
    
    def switch_branch(self, branch_name: str):
        """Switch to a different branch"""
        logger.info(f"Switching to branch: {branch_name}")
        
        # Click branch selector
        self.click_element(self.branch_selector)
        
        # Click on the branch name
        branch_option = f"[data-testid='branch-option-{branch_name}']"
        self.click_element(branch_option)
        
        # Wait for branch switch
        self.wait_for_url(f"**/{branch_name}**", timeout=10000)
        logger.info(f"Switched to branch '{branch_name}'")
        return self
    
    def get_current_branch(self) -> str:
        """Get current branch name"""
        branch_selector = self.page.locator(self.branch_selector)
        return branch_selector.text_content().strip()
    
    def get_clone_url(self) -> str:
        """Get repository clone URL"""
        self.click_element(self.clone_button)
        clone_url_element = self.page.locator(self.clone_url_input)
        return clone_url_element.input_value()
    
    def copy_clone_url(self):
        """Copy clone URL to clipboard"""
        self.click_element(self.copy_clone_url_button)
        logger.info("Clone URL copied to clipboard")
        return self
    
    def navigate_to_settings(self):
        """Navigate to repository settings"""
        self.click_settings_tab()
        self.wait_for_url("**/settings**", timeout=10000)
        return self
    
    def delete_repository(self, repo_name: str):
        """Delete the repository"""
        logger.info(f"Deleting repository: {repo_name}")
        
        # Navigate to settings
        self.navigate_to_settings()
        
        # Scroll to danger zone
        danger_zone = "[data-testid='danger-zone']"
        self.scroll_to_element(danger_zone)
        
        # Click delete repository button
        self.click_element(self.delete_repository_button)
        
        # Fill confirmation
        self.fill_text(self.delete_confirmation_input, repo_name)
        
        # Confirm deletion
        self.click_element(self.confirm_delete_button)
        
        # Wait for deletion confirmation
        self.wait_for_url("**/dashboard**", timeout=15000)
        logger.info(f"Repository '{repo_name}' deleted successfully")
        return self
    
    def is_repository_empty(self) -> bool:
        """Check if repository is empty"""
        empty_indicator = "[data-testid='empty-repository']"
        return self.is_element_visible(empty_indicator, timeout=3000)
    
    def get_file_list(self) -> list:
        """Get list of files in the repository"""
        file_elements = self.page.locator("[data-testid='file-item']")
        files = []
        
        for i in range(file_elements.count()):
            file_element = file_elements.nth(i)
            filename = file_element.locator("[data-testid='file-name']").text_content()
            files.append(filename.strip())
        
        return files
    
    def get_branch_list(self) -> list:
        """Get list of branches"""
        self.click_element(self.branch_selector)
        
        branch_elements = self.page.locator("[data-testid='branch-option']")
        branches = []
        
        for i in range(branch_elements.count()):
            branch_element = branch_elements.nth(i)
            branch_name = branch_element.text_content()
            branches.append(branch_name.strip())
        
        # Close branch selector
        self.page.keyboard.press("Escape")
        
        return branches
    
    def get_repository_stats(self) -> dict:
        """Get repository statistics"""
        stats = {}
        
        # Get commit count
        commit_count_element = "[data-testid='commit-count']"
        if self.is_element_visible(commit_count_element):
            stats['commits'] = self.get_text(commit_count_element)
        
        # Get branch count
        branches = self.get_branch_list()
        stats['branches'] = len(branches)
        
        # Get file count
        files = self.get_file_list()
        stats['files'] = len(files)
        
        return stats
    
    def search_in_repository(self, query: str):
        """Search within the repository"""
        search_input = "[data-testid='repository-search-input']"
        self.fill_text(search_input, query)
        self.page.keyboard.press("Enter")
        
        # Wait for search results
        self.wait_for_network_idle()
        logger.info(f"Searched for: {query}")
        return self
    
    def get_search_results(self) -> list:
        """Get search results"""
        result_elements = self.page.locator("[data-testid='search-result']")
        results = []
        
        for i in range(result_elements.count()):
            result_element = result_elements.nth(i)
            result_text = result_element.text_content()
            results.append(result_text.strip())
        
        return results
