"""
Pytest configuration and fixtures for GitHub QA Automation Tests
"""

import pytest
from playwright.sync_api import Playwright, Browser, BrowserContext, Page
from loguru import logger
import config


@pytest.fixture(scope="session")
def playwright_instance() -> Playwright:
    """Playwright instance fixture"""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session", params=["chromium", "firefox", "webkit"])
def browser_type(request, playwright_instance: Playwright):
    """Browser type fixture for cross-browser testing"""
    browser_name = request.param
    logger.info(f"Starting browser: {browser_name}")
    return getattr(playwright_instance, browser_name)


@pytest.fixture(scope="function")
def browser(browser_type) -> Browser:
    """Browser fixture"""
    browser = browser_type.launch(
        headless=config.HEADLESS,
        slow_mo=100 if not config.HEADLESS else 0
    )
    yield browser
    browser.close()


@pytest.fixture(scope="function")
def context(browser: Browser) -> BrowserContext:
    """Browser context fixture with common settings"""
    context = browser.new_context(
        viewport={"width": 1280, "height": 720},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    )
    
    # Set default timeouts
    context.set_default_timeout(config.BROWSER_TIMEOUT)
    context.set_default_navigation_timeout(config.PAGE_LOAD_TIMEOUT)
    
    yield context
    context.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext) -> Page:
    """Page fixture"""
    page = context.new_page()
    
    # Add request/response logging
    page.on("request", lambda request: logger.debug(f"Request: {request.method} {request.url}"))
    page.on("response", lambda response: logger.debug(f"Response: {response.status} {response.url}"))
    
    yield page


@pytest.fixture(scope="session")
def api_client():
    """GitHub API client fixture"""
    from api.github_api import GitHubAPIClient
    return GitHubAPIClient(
        token=config.TEST_TOKEN,
        base_url=config.GITHUB_API_URL
    )


@pytest.fixture(scope="function")
def authenticated_page(page: Page):
    """Page fixture with GitHub authentication"""
    from pages.login_page import LoginPage
    
    login_page = LoginPage(page)
    login_page.navigate()
    login_page.login(config.TEST_USERNAME, config.TEST_TOKEN)
    
    # Wait for successful login
    page.wait_for_url("**/dashboard**", timeout=30000)
    logger.info("Successfully authenticated via UI")
    
    yield page


@pytest.fixture(scope="function", autouse=True)
def test_setup_teardown(request):
    """Setup and teardown for each test"""
    test_name = request.node.name
    logger.info(f"Starting test: {test_name}")
    
    yield
    
    logger.info(f"Completed test: {test_name}")


@pytest.fixture(scope="session")
def test_repository_cleanup():
    """Cleanup test repositories after session"""
    created_repos = []
    
    def track_repo(repo_name: str):
        created_repos.append(repo_name)
    
    yield track_repo
    
    # Cleanup after all tests
    if created_repos:
        from api.github_api import GitHubAPIClient
        api_client = GitHubAPIClient(config.TEST_TOKEN, config.GITHUB_API_URL)
        for repo_name in created_repos:
            try:
                api_client.delete_repository(config.TEST_USERNAME, repo_name)
                logger.info(f"Cleaned up repository: {repo_name}")
            except Exception as e:
                logger.warning(f"Failed to cleanup repository {repo_name}: {e}")


def pytest_configure(config):
    """Pytest configuration hook"""
    # Add custom markers
    config.addinivalue_line(
        "markers", "smoke: mark test as smoke test"
    )
    config.addinivalue_line(
        "markers", "api: mark test as API test"
    )
    config.addinivalue_line(
        "markers", "ui: mark test as UI test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )


def pytest_runtest_setup(item):
    """Pre-test setup hook"""
    # Skip tests based on markers if needed
    pass


def pytest_runtest_teardown(item, nextitem):
    """Post-test teardown hook"""
    # Clean up any test artifacts
    pass


def pytest_html_report_title(report):
    """Customize HTML report title"""
    report.title = "GitHub QA Automation Test Report"
