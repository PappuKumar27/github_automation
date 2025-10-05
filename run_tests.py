#!/usr/bin/env python3
"""
GitHub QA Automation Test Runner
Provides convenient commands for running different test suites
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Command: {command}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=False)
        print(f"\n✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ {description} failed with exit code {e.returncode}")
        return False


def check_environment():
    """Check if environment is properly set up"""
    print("🔍 Checking environment setup...")
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("❌ .env file not found. Please copy env.template to .env and configure it.")
        return False
    
    # Check if required environment variables are set
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = ['GITHUB_USERNAME', 'GITHUB_TOKEN']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        return False
    
    print("✅ Environment setup looks good")
    return True


def install_dependencies():
    """Install required dependencies"""
    commands = [
        ("pip install -r requirements.txt", "Installing Python dependencies"),
        ("playwright install", "Installing Playwright browsers")
    ]
    
    for command, description in commands:
        if not run_command(command, description):
            return False
    
    return True


def run_tests(test_type, browser=None, headless=False, parallel=False, html_report=False):
    """Run tests with specified options"""
    cmd_parts = ["pytest"]
    
    # Add test type marker
    if test_type == "all":
        pass  # Run all tests
    elif test_type in ["api", "ui", "integration", "smoke"]:
        cmd_parts.append(f"-m {test_type}")
    
    # Add browser option
    if browser:
        cmd_parts.append(f"--browser {browser}")
    
    # Add headless option
    if headless:
        cmd_parts.append("--headless")
    
    # Add parallel execution
    if parallel:
        cmd_parts.append("-n auto")
    
    # Add HTML report
    if html_report:
        cmd_parts.append("--html=reports/pytest_report.html --self-contained-html")
    
    # Add verbose output
    cmd_parts.append("-v")
    
    command = " ".join(cmd_parts)
    description = f"Running {test_type} tests"
    
    if browser:
        description += f" with {browser} browser"
    if headless:
        description += " in headless mode"
    if parallel:
        description += " with parallel execution"
    if html_report:
        description += " with HTML report"
    
    return run_command(command, description)


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="GitHub QA Automation Test Runner")
    
    parser.add_argument(
        "command",
        choices=["install", "check", "test"],
        help="Command to run"
    )
    
    parser.add_argument(
        "--type",
        choices=["all", "api", "ui", "integration", "smoke"],
        default="all",
        help="Type of tests to run (default: all)"
    )
    
    parser.add_argument(
        "--browser",
        choices=["chromium", "firefox", "webkit"],
        help="Browser to use for UI tests"
    )
    
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run browsers in headless mode"
    )
    
    parser.add_argument(
        "--parallel",
        action="store_true",
        help="Run tests in parallel"
    )
    
    parser.add_argument(
        "--html-report",
        action="store_true",
        help="Generate HTML test report"
    )
    
    args = parser.parse_args()
    
    # Create reports directory
    os.makedirs("reports", exist_ok=True)
    
    if args.command == "install":
        print("🚀 Installing GitHub QA Automation dependencies...")
        if install_dependencies():
            print("\n✅ Installation completed successfully!")
            print("\nNext steps:")
            print("1. Copy env.template to .env")
            print("2. Configure your GitHub credentials in .env")
            print("3. Run: python run_tests.py check")
        else:
            print("\n❌ Installation failed!")
            sys.exit(1)
    
    elif args.command == "check":
        print("🔍 Checking GitHub QA Automation setup...")
        if check_environment():
            print("\n✅ Environment check passed!")
            print("\nYou can now run tests with:")
            print("python run_tests.py test")
        else:
            print("\n❌ Environment check failed!")
            print("\nPlease fix the issues above and try again.")
            sys.exit(1)
    
    elif args.command == "test":
        print("🧪 Running GitHub QA Automation tests...")
        
        # Check environment first
        if not check_environment():
            print("\n❌ Environment check failed. Please fix the issues and try again.")
            sys.exit(1)
        
        # Run tests
        if run_tests(
            test_type=args.type,
            browser=args.browser,
            headless=args.headless,
            parallel=args.parallel,
            html_report=args.html_report
        ):
            print("\n✅ All tests completed successfully!")
            
            if args.html_report:
                print(f"\n📊 HTML report generated: reports/pytest_report.html")
        else:
            print("\n❌ Some tests failed!")
            sys.exit(1)


if __name__ == "__main__":
    main()
