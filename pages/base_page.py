"""
Base Page Object class with common functionality
"""

from playwright.sync_api import Page, Locator
from loguru import logger
import config


class BasePage:
    """Base page class with common page operations"""
    
    def __init__(self, page: Page):
        self.page = page
        self.timeout = config.BROWSER_TIMEOUT
    
    def navigate(self, url: str):
        """Navigate to a specific URL"""
        logger.info(f"Navigating to: {url}")
        self.page.goto(url, wait_until="networkidle")
        
    def wait_for_element(self, selector: str, timeout: int = None) -> Locator:
        """Wait for element to be visible"""
        timeout = timeout or self.timeout
        logger.debug(f"Waiting for element: {selector}")
        return self.page.locator(selector).first.wait_for(
            state="visible", 
            timeout=timeout
        )
    
    def click_element(self, selector: str, timeout: int = None):
        """Click on an element"""
        timeout = timeout or self.timeout
        logger.debug(f"Clicking element: {selector}")
        element = self.page.locator(selector).first
        element.wait_for(state="visible", timeout=timeout)
        element.click()
    
    def fill_text(self, selector: str, text: str, timeout: int = None):
        """Fill text in an input field"""
        timeout = timeout or self.timeout
        logger.debug(f"Filling text in {selector}: {text}")
        element = self.page.locator(selector).first
        element.wait_for(state="visible", timeout=timeout)
        element.fill(text)
    
    def get_text(self, selector: str, timeout: int = None) -> str:
        """Get text content of an element"""
        timeout = timeout or self.timeout
        logger.debug(f"Getting text from: {selector}")
        element = self.page.locator(selector).first
        element.wait_for(state="visible", timeout=timeout)
        return element.text_content()
    
    def is_element_visible(self, selector: str, timeout: int = 5000) -> bool:
        """Check if element is visible"""
        try:
            self.page.locator(selector).first.wait_for(
                state="visible", 
                timeout=timeout
            )
            return True
        except Exception:
            return False
    
    def wait_for_url(self, url_pattern: str, timeout: int = None):
        """Wait for URL to match pattern"""
        timeout = timeout or self.timeout
        logger.debug(f"Waiting for URL pattern: {url_pattern}")
        self.page.wait_for_url(url_pattern, timeout=timeout)
    
    def take_screenshot(self, name: str):
        """Take a screenshot"""
        screenshot_path = f"screenshots/{name}.png"
        logger.info(f"Taking screenshot: {screenshot_path}")
        self.page.screenshot(path=screenshot_path)
        return screenshot_path
    
    def get_current_url(self) -> str:
        """Get current page URL"""
        return self.page.url
    
    def refresh_page(self):
        """Refresh the current page"""
        logger.info("Refreshing page")
        self.page.reload(wait_until="networkidle")
    
    def scroll_to_element(self, selector: str):
        """Scroll to an element"""
        logger.debug(f"Scrolling to element: {selector}")
        element = self.page.locator(selector).first
        element.scroll_into_view_if_needed()
    
    def wait_for_network_idle(self, timeout: int = None):
        """Wait for network to be idle"""
        timeout = timeout or self.timeout
        logger.debug("Waiting for network idle")
        self.page.wait_for_load_state("networkidle", timeout=timeout)
    
    def execute_javascript(self, script: str, *args):
        """Execute JavaScript on the page"""
        logger.debug(f"Executing JavaScript: {script}")
        return self.page.evaluate(script, *args)
