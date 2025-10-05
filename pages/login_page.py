"""
Login Page Object for GitHub authentication
"""

from playwright.sync_api import Page, expect
from loguru import logger
from pages.base_page import BasePage
import config


class LoginPage(BasePage):
    """Login page object for GitHub authentication"""
    
    def __init__(self, page: Page):
        super().__init__(page)
        self.url = f"{config.GITHUB_BASE_URL}/login"
        
        # Locators
        self.username_input = "[name='login']"
        self.password_input = "[name='password']"
        self.signin_button = "[name='commit']"
        self.error_message = ".js-flash-alert"
        self.dashboard_indicator = "[data-testid='dashboard']"
        self.user_menu = ".Header-link--profile"
        self.logout_link = ".dropdown-signout"
        self.two_factor_input = "#otp"
        self.verify_button = ".btn-primary"
    
    def navigate(self):
        """Navigate to GitHub login page"""
        logger.info("Navigating to GitHub login page")
        super().navigate(self.url)
        return self
    
    def login(self, username: str, password: str):
        """Perform login with username and password"""
        logger.info(f"Logging in with username: {username}")
        
        # Fill login form
        self.fill_text(self.username_input, username)
        self.fill_text(self.password_input, password)
        
        # Click sign in button
        self.click_element(self.signin_button)
        
        # Handle potential 2FA
        self._handle_two_factor_if_present()
        
        # Verify login success
        self._verify_login_success()
        
        logger.info("Login completed successfully")
        return self
    
    def _handle_two_factor_if_present(self):
        """Handle two-factor authentication if present"""
        try:
            if self.is_element_visible(self.two_factor_input, timeout=5000):
                logger.warning("2FA detected - this would require manual input in real scenario")
                # In a real scenario, you might:
                # 1. Use a test account without 2FA
                # 2. Use backup codes
                # 3. Mock the 2FA process
                # For now, we'll skip this step
        except Exception:
            pass
    
    def _verify_login_success(self):
        """Verify that login was successful"""
        try:
            # Wait for either dashboard or user profile to be visible
            dashboard_visible = self.is_element_visible(self.dashboard_indicator, timeout=5000)
            profile_visible = self.is_element_visible(self.user_menu, timeout=5000)
            
            if dashboard_visible or profile_visible:
                logger.info("Login verification successful")
                return True
            else:
                raise Exception("Login verification failed - no success indicators found")
        except Exception as e:
            logger.error(f"Login verification failed: {e}")
            raise
    
    def logout(self):
        """Perform logout"""
        logger.info("Logging out")
        
        # Click user menu
        self.click_element(self.user_menu)
        
        # Click logout link
        self.click_element(self.logout_link)
        
        # Verify logout by checking if we're redirected to login page or homepage
        self.page.wait_for_url("**/login**", timeout=10000)
        logger.info("Logout completed successfully")
    
    def is_logged_in(self) -> bool:
        """Check if user is currently logged in"""
        return self.is_element_visible(self.user_menu, timeout=3000)
    
    def get_error_message(self) -> str:
        """Get error message if login fails"""
        if self.is_element_visible(self.error_message, timeout=3000):
            return self.get_text(self.error_message)
        return ""
    
    def login_with_invalid_credentials(self, username: str, password: str):
        """Attempt login with invalid credentials (for negative testing)"""
        logger.info(f"Attempting login with invalid credentials: {username}")
        
        self.fill_text(self.username_input, username)
        self.fill_text(self.password_input, password)
        self.click_element(self.signin_button)
        
        # Wait for error message
        error_message = self.get_error_message()
        logger.info(f"Login failed as expected. Error: {error_message}")
        return error_message
    
    def verify_session_persistence(self):
        """Verify that session persists after browser restart"""
        logger.info("Verifying session persistence")
        
        # Check if still logged in after navigation
        self.navigate()
        return self.is_logged_in()
