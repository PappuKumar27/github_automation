"""
Utility functions for GitHub QA Automation Tests
Provides common helpers for test data generation, file operations, and test utilities
"""

import os
import random
import string
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from loguru import logger
import config


class TestDataGenerator:
    """Generate test data for GitHub operations"""
    
    @staticmethod
    def generate_random_string(length: int = 10, prefix: str = "") -> str:
        """Generate a random string"""
        random_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
        return f"{prefix}{random_suffix}" if prefix else random_suffix
    
    @staticmethod
    def generate_repository_name(prefix: str = "test-repo") -> str:
        """Generate a unique repository name"""
        timestamp = int(time.time())
        random_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
        return f"{prefix}-{timestamp}-{random_suffix}"
    
    @staticmethod
    def generate_issue_title(prefix: str = "Test Issue") -> str:
        """Generate a test issue title"""
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        return f"{prefix} - {timestamp}"
    
    @staticmethod
    def generate_issue_body() -> str:
        """Generate a test issue body"""
        return f"""## Test Issue Description

This is an automated test issue created on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}.

### Test Details:
- **Created by**: QA Automation
- **Purpose**: Testing issue creation functionality
- **Priority**: Low
- **Type**: Test

### Steps to Reproduce:
1. This is a test issue
2. No actual reproduction steps needed
3. This issue will be closed automatically

### Expected Behavior:
- Issue should be created successfully
- Issue should be visible in the repository
- Issue should be closable

### Additional Notes:
This issue is part of automated testing and will be cleaned up after test completion.
"""
    
    @staticmethod
    def generate_pull_request_title(prefix: str = "Test PR") -> str:
        """Generate a test pull request title"""
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        return f"{prefix} - {timestamp}"
    
    @staticmethod
    def generate_pull_request_body() -> str:
        """Generate a test pull request body"""
        return f"""## Test Pull Request

This is an automated test pull request created on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}.

### Changes Made:
- Added test file for automated testing
- Updated documentation
- No functional changes

### Testing:
- [x] Automated tests pass
- [x] Manual testing completed
- [x] Code review completed

### Additional Notes:
This PR is part of automated testing and will be merged/closed automatically.
"""
    
    @staticmethod
    def generate_file_content(filename: str = None) -> str:
        """Generate test file content"""
        filename = filename or "test_file.md"
        extension = os.path.splitext(filename)[1].lower()
        
        if extension == '.md':
            return f"""# {filename}

## Test File

This is a test file created by automated testing on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}.

### Content:
- **File**: {filename}
- **Created**: {datetime.now().isoformat()}
- **Purpose**: Automated testing

### Features:
- Markdown formatting
- Code blocks
- Lists and tables

```python
def test_function():
    return "This is a test"
```

### Test Data:
| Field | Value |
|-------|-------|
| Name | {filename} |
| Type | Test File |
| Status | Active |

---
*This file was created by GitHub QA Automation*
"""
        elif extension == '.py':
            return f'''"""
Test Python file created by automated testing
Created: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""

import os
import time
from datetime import datetime


class TestClass:
    """Test class for automated testing"""
    
    def __init__(self):
        self.created_at = datetime.now()
        self.filename = "{filename}"
    
    def test_method(self):
        """Test method"""
        return f"Test method from {{self.filename}}"
    
    def get_info(self):
        """Get test file information"""
        return {{
            "filename": self.filename,
            "created_at": self.created_at.isoformat(),
            "type": "test_file"
        }}


if __name__ == "__main__":
    test_obj = TestClass()
    print(test_obj.get_info())
'''
        elif extension == '.json':
            return json.dumps({
                "filename": filename,
                "created_at": datetime.now().isoformat(),
                "type": "test_file",
                "data": {
                    "test_string": "This is a test",
                    "test_number": random.randint(1, 100),
                    "test_boolean": True,
                    "test_array": [1, 2, 3, "test"]
                },
                "metadata": {
                    "created_by": "qa_automation",
                    "purpose": "testing",
                    "version": "1.0"
                }
            }, indent=2)
        else:
            return f"""Test file: {filename}
Created: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Purpose: Automated testing

This is a plain text test file created by GitHub QA Automation.
"""


class FileOperations:
    """File operation utilities"""
    
    @staticmethod
    def create_test_directory(path: str) -> str:
        """Create a test directory if it doesn't exist"""
        if not os.path.exists(path):
            os.makedirs(path)
            logger.info(f"Created directory: {path}")
        return path
    
    @staticmethod
    def cleanup_test_files(directory: str, pattern: str = "*test*"):
        """Clean up test files from a directory"""
        import glob
        
        test_files = glob.glob(os.path.join(directory, pattern))
        for file_path in test_files:
            try:
                if os.path.isfile(file_path):
                    os.remove(file_path)
                    logger.info(f"Removed test file: {file_path}")
            except Exception as e:
                logger.warning(f"Failed to remove {file_path}: {e}")
    
    @staticmethod
    def save_test_data(data: Dict[str, Any], filename: str, directory: str = "test_data"):
        """Save test data to JSON file"""
        FileOperations.create_test_directory(directory)
        file_path = os.path.join(directory, filename)
        
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        
        logger.info(f"Saved test data to: {file_path}")
        return file_path
    
    @staticmethod
    def load_test_data(filename: str, directory: str = "test_data") -> Dict[str, Any]:
        """Load test data from JSON file"""
        file_path = os.path.join(directory, filename)
        
        if not os.path.exists(file_path):
            logger.warning(f"Test data file not found: {file_path}")
            return {}
        
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        logger.info(f"Loaded test data from: {file_path}")
        return data


class TestHelpers:
    """Common test helper functions"""
    
    @staticmethod
    def wait_for_condition(condition_func, timeout: int = 30, interval: float = 1.0) -> bool:
        """Wait for a condition to be true"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                if condition_func():
                    return True
            except Exception:
                pass
            
            time.sleep(interval)
        
        return False
    
    @staticmethod
    def retry_operation(operation_func, max_retries: int = 3, delay: float = 1.0):
        """Retry an operation until it succeeds or max retries reached"""
        for attempt in range(max_retries):
            try:
                return operation_func()
            except Exception as e:
                if attempt == max_retries - 1:
                    raise e
                logger.warning(f"Operation failed (attempt {attempt + 1}), retrying in {delay}s: {e}")
                time.sleep(delay)
    
    @staticmethod
    def generate_test_summary(test_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate a test summary from test results"""
        total_tests = len(test_results)
        passed_tests = sum(1 for result in test_results if result.get('status') == 'passed')
        failed_tests = sum(1 for result in test_results if result.get('status') == 'failed')
        skipped_tests = sum(1 for result in test_results if result.get('status') == 'skipped')
        
        return {
            'total': total_tests,
            'passed': passed_tests,
            'failed': failed_tests,
            'skipped': skipped_tests,
            'success_rate': (passed_tests / total_tests * 100) if total_tests > 0 else 0,
            'timestamp': datetime.now().isoformat()
        }
    
    @staticmethod
    def format_duration(seconds: float) -> str:
        """Format duration in seconds to human readable format"""
        if seconds < 60:
            return f"{seconds:.2f}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            remaining_seconds = seconds % 60
            return f"{minutes}m {remaining_seconds:.2f}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            remaining_seconds = seconds % 60
            return f"{hours}h {minutes}m {remaining_seconds:.2f}s"


class EnvironmentUtils:
    """Environment and configuration utilities"""
    
    @staticmethod
    def validate_environment() -> bool:
        """Validate that all required environment variables are set"""
        required_vars = ['GITHUB_USERNAME', 'GITHUB_TOKEN']
        missing_vars = []
        
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            logger.error(f"Missing required environment variables: {', '.join(missing_vars)}")
            return False
        
        logger.info("Environment validation passed")
        return True
    
    @staticmethod
    def get_test_config() -> Dict[str, Any]:
        """Get test configuration"""
        return {
            'github_username': os.getenv('GITHUB_USERNAME'),
            'github_token': os.getenv('GITHUB_TOKEN'),
            'github_email': os.getenv('GITHUB_EMAIL', 'test@example.com'),
            'headless': os.getenv('HEADLESS', 'false').lower() == 'true',
            'browser_timeout': int(os.getenv('BROWSER_TIMEOUT', '30000')),
            'api_timeout': int(os.getenv('API_TIMEOUT', '30'))
        }
    
    @staticmethod
    def create_env_template():
        """Create .env template file"""
        template_content = """# GitHub QA Automation Environment Variables
# Copy this file to .env and fill in your values

# Required: GitHub credentials
GITHUB_USERNAME=your_github_username
GITHUB_TOKEN=your_github_personal_access_token
GITHUB_EMAIL=your_email@example.com

# Optional: Browser settings
HEADLESS=false
BROWSER_TIMEOUT=30000
PAGE_LOAD_TIMEOUT=60000

# Optional: API settings
API_TIMEOUT=30
API_RETRIES=3
RATE_LIMIT_DELAY=2

# Optional: Test settings
TEST_REPO_PREFIX=qa-test-repo
CLEANUP_AFTER_TESTS=true
"""
        
        with open('.env.template', 'w') as f:
            f.write(template_content)
        
        logger.info("Created .env.template file")
        return '.env.template'


class DataValidation:
    """Data validation utilities"""
    
    @staticmethod
    def validate_repository_data(repo_data: Dict[str, Any]) -> bool:
        """Validate repository data structure"""
        required_fields = ['name', 'full_name', 'owner', 'html_url']
        
        for field in required_fields:
            if field not in repo_data:
                logger.error(f"Missing required field in repository data: {field}")
                return False
        
        return True
    
    @staticmethod
    def validate_issue_data(issue_data: Dict[str, Any]) -> bool:
        """Validate issue data structure"""
        required_fields = ['number', 'title', 'state', 'html_url']
        
        for field in required_fields:
            if field not in issue_data:
                logger.error(f"Missing required field in issue data: {field}")
                return False
        
        return True
    
    @staticmethod
    def validate_pull_request_data(pr_data: Dict[str, Any]) -> bool:
        """Validate pull request data structure"""
        required_fields = ['number', 'title', 'state', 'head', 'base', 'html_url']
        
        for field in required_fields:
            if field not in pr_data:
                logger.error(f"Missing required field in PR data: {field}")
                return False
        
        return True
