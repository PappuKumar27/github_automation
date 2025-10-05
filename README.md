# GitHub QA Automation Test Suite

A comprehensive test automation framework for GitHub operations using Playwright and Python.

## Features

- **API Testing**: Complete GitHub API testing with repository, issue, and pull request operations
- **UI Testing**: End-to-end UI testing using Playwright for GitHub web interface
- **Integration Testing**: Combined API and UI testing for comprehensive coverage
- **Cross-browser Testing**: Support for Chromium, Firefox, and WebKit browsers
- **Test Data Management**: Automated test data creation, tracking, and cleanup
- **Comprehensive Reporting**: Detailed test reports with screenshots and logs

## Project Structure

```
github-qa-automation/
├── api/                    # API client and related modules
│   ├── __init__.py
│   └── github_api.py      # GitHub API client
├── pages/                 # Page Object Model classes
│   ├── __init__.py
│   ├── base_page.py       # Base page class
│   ├── login_page.py      # Login page object
│   ├── repository_page.py # Repository page object
│   ├── issue_page.py      # Issue page object
│   └── pull_request_page.py # Pull request page object
├── tests/                 # Test suites
│   ├── __init__.py
│   ├── test_api.py        # API tests
│   ├── test_ui.py         # UI tests
│   └── test_integration.py # Integration tests
├── utils/                 # Utility functions
│   ├── __init__.py
│   ├── test_helpers.py    # Test helper functions
│   └── test_data_manager.py # Test data management
├── logs/                  # Test logs
├── config.py              # Configuration settings
├── conftest.py            # Pytest configuration
├── requirements.txt       # Python dependencies
└── .env.template         # Environment variables template
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- Git
- GitHub account with Personal Access Token

### 2. Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd github-qa-automation
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install Playwright browsers:
```bash
playwright install
```

### 3. Environment Configuration

1. Copy the environment template:
```bash
cp env.template .env
```

2. Edit `.env` file with your GitHub credentials:
```bash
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
```

### 4. GitHub Personal Access Token

1. Go to GitHub Settings > Developer settings > Personal access tokens
2. Generate a new token with the following scopes:
   - `repo` (Full control of private repositories)
   - `user` (Update user data)
   - `delete_repo` (Delete repositories)
3. Copy the token and add it to your `.env` file

## Running Tests

### Run All Tests
```bash
pytest
```

### Run Specific Test Suites
```bash
# API tests only
pytest -m api

# UI tests only
pytest -m ui

# Integration tests only
pytest -m integration

# Smoke tests only
pytest -m smoke
```

### Run Tests with Specific Browser
```bash
# Chromium only
pytest --browser chromium

# Firefox only
pytest --browser firefox

# WebKit only
pytest --browser webkit
```

### Run Tests in Headless Mode
```bash
pytest --headless
```

### Run Tests with Parallel Execution
```bash
pytest -n 4  # Run with 4 parallel workers
```

### Generate HTML Report
```bash
pytest --html=reports/report.html --self-contained-html
```

## Test Categories

### API Tests (`test_api.py`)
- Repository operations (create, read, update, delete)
- File operations (create, update, delete)
- Issue management (create, update, close, reopen)
- Pull request operations (create, merge, review)
- Branch management
- Search functionality
- Rate limiting

### UI Tests (`test_ui.py`)
- Login/logout functionality
- Repository creation and management
- File operations through web interface
- Issue creation and management
- Pull request creation and review
- Navigation and user interface elements

### Integration Tests (`test_integration.py`)
- API create → UI verify workflows
- UI create → API verify workflows
- Cross-platform data consistency
- Comprehensive end-to-end scenarios

## Test Data Management

The framework includes comprehensive test data management:

- **Automatic Cleanup**: Test data is automatically tracked and cleaned up
- **Data Tracking**: All created resources are tracked for cleanup
- **Environment Management**: Setup and teardown of test environments
- **Data Persistence**: Test data is saved for debugging and analysis

## Configuration Options

### Browser Configuration
- `HEADLESS`: Run browsers in headless mode (true/false)
- `BROWSER_TIMEOUT`: Default browser timeout in milliseconds
- `PAGE_LOAD_TIMEOUT`: Page load timeout in milliseconds

### API Configuration
- `API_TIMEOUT`: API request timeout in seconds
- `API_RETRIES`: Number of retries for failed API requests
- `RATE_LIMIT_DELAY`: Delay between requests to respect rate limits

### Test Configuration
- `TEST_REPO_PREFIX`: Prefix for test repository names
- `CLEANUP_AFTER_TESTS`: Automatically cleanup test data after tests

## Logging

The framework uses structured logging with:
- **File Logging**: Detailed logs saved to `logs/tests.log`
- **Console Logging**: Real-time test progress
- **Log Rotation**: Automatic log file rotation
- **Debug Information**: Comprehensive debugging information

## Troubleshooting

### Common Issues

1. **Authentication Errors**
   - Verify GitHub token has correct permissions
   - Check username and email in `.env` file

2. **Browser Issues**
   - Ensure Playwright browsers are installed: `playwright install`
   - Check browser timeout settings

3. **Rate Limiting**
   - Increase `RATE_LIMIT_DELAY` in configuration
   - Use GitHub token with higher rate limits

4. **Test Failures**
   - Check logs in `logs/tests.log`
   - Verify network connectivity
   - Ensure GitHub service is available

### Debug Mode

Run tests with debug logging:
```bash
pytest --log-cli-level=DEBUG
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review test logs
3. Create an issue in the repository
4. Contact the development team
