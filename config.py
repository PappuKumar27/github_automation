"""
Configuration module for GitHub QA Automation Tests
Handles environment variables, logging, and test settings
"""

import os
import sys
from loguru import logger
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Ensure logs directory exists
os.makedirs("logs", exist_ok=True)

# Configure loguru logging
logger.remove()  # Remove default handler
logger.add(
    "logs/tests.log",
    rotation="10 MB",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}",
    backtrace=True,
    diagnose=True
)
logger.add(
    sys.stdout,
    level="INFO",
    format="{time:HH:mm:ss} | {level} | {message}",
    colorize=True
)

# GitHub Configuration
GITHUB_BASE_URL = "https://github.com"
GITHUB_API_URL = "https://api.github.com"

# Test Configuration
TEST_USERNAME = os.getenv("GITHUB_USERNAME")
TEST_TOKEN = os.getenv("GITHUB_TOKEN") 
TEST_REPO_NAME = "qa-automation-test-repo"
TEST_EMAIL = os.getenv("GITHUB_EMAIL", "test@example.com")

# Browser Configuration
DEFAULT_BROWSER = "chromium"
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
BROWSER_TIMEOUT = 30000  # 30 seconds
PAGE_LOAD_TIMEOUT = 60000  # 60 seconds

# API Configuration
API_TIMEOUT = 30
API_RETRIES = 3
RATE_LIMIT_DELAY = 2

# Test Data Configuration
TEST_DATA = {
    "repository": {
        "name": TEST_REPO_NAME,
        "description": "Test repository for QA automation testing",
        "private": False,
        "auto_init": True
    },
    "test_file": {
        "name": "test_file.md",
        "content": "# Test File\n\nThis is a test file created by automated tests.",
        "commit_message": "Add test file via automation"
    }
}

# Validation
def validate_config():
    """Validate that required configuration is present"""
    missing_vars = []
    
    if not TEST_USERNAME:
        missing_vars.append("GITHUB_USERNAME")
    if not TEST_TOKEN:
        missing_vars.append("GITHUB_TOKEN")
    
    if missing_vars:
        error_msg = f"Missing required environment variables: {', '.join(missing_vars)}"
        logger.error(error_msg)
        raise ValueError(error_msg)
    
    logger.info("Configuration validation passed")
    return True

# Initialize configuration validation
if __name__ != "__main__":
    validate_config()
