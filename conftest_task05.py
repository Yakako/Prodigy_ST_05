"""
conftest.py
Playwright + Pytest configuration
PRODIGY INFOTECH — Task-05: Checkout Automation
"""

import os
import pytest
from datetime import datetime
from playwright.sync_api import sync_playwright


def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line("markers", "auth: Authentication / login tests")
    config.addinivalue_line("markers", "inventory: Product browsing tests")
    config.addinivalue_line("markers", "cart: Shopping cart tests")
    config.addinivalue_line("markers", "checkout: Checkout form tests")
    config.addinivalue_line("markers", "e2e: Full end-to-end journey tests")
    config.addinivalue_line("markers", "validation: Form validation tests")


def pytest_html_report_title(report):
    report.title = "Prodigy Infotech — Task-05 Checkout Automation Report"


def pytest_html_env(report, environment):
    environment["Project"]      = "Task-05 E-Commerce Checkout Automation"
    environment["Organization"] = "Prodigy Infotech"
    environment["Target"]       = "https://www.saucedemo.com"
    environment["Tool"]         = "Playwright (Python) + Pytest"
    environment["Browser"]      = "Chromium (Headless)"
    environment["Date"]         = datetime.now().strftime("%B %d, %Y %H:%M")
    environment["User"]         = "standard_user"


# Ensure screenshot directory exists
os.makedirs("reports/screenshots", exist_ok=True)


# ── Capture pass/fail for reporting ──────────────────────────
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
