
import json
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

from automation.pages.home_page import HomePage
from automation.pages.login_page import LoginPage


"""
Login functionality tests for the Harbourfield Bank application.

Verifies successful and unsuccessful authentication scenarios using
data-driven test cases loaded from JSON files.

Uses Page Objects to encapsulate page interactions while keeping
test assertions focused on expected application behaviour.

Covers:
- Successful login with valid credentials.
- Rejected login attempts with invalid credentials.
- Validation of incomplete login forms.
- Verification of expected error messages using shared test data.
"""


DATA_DIR = Path(__file__).parent / "data"

with (DATA_DIR / "valid_login_scenarios.json").open() as file:
    VALID_LOGIN_SCENARIOS = json.load(file)

with (DATA_DIR / "invalid_login_scenarios.json").open() as file:
    INVALID_LOGIN_SCENARIOS = json.load(file)


@pytest.mark.parametrize(
    "scenario",
    VALID_LOGIN_SCENARIOS,
    ids=lambda scenario: scenario["id"],
)
def test_successful_login(page: Page, scenario: dict) -> None:
    login_page = LoginPage(page)
    home_page = HomePage(page)

    page.goto(".")

    login_page.login(
        username=scenario["username"],
        password=scenario["password"],
    )

    expect(home_page.logout_link).to_be_visible()


@pytest.mark.parametrize(
    "scenario",
    INVALID_LOGIN_SCENARIOS,
    ids=lambda scenario: scenario["id"],
)
def test_failed_login(
    page: Page,
    scenario: dict,
    expected_messages: dict[str, dict[str, str]],
) -> None:
    login_page = LoginPage(page)
    home_page = HomePage(page)

    page.goto(".")

    login_page.login(
        username=scenario["username"],
        password=scenario["password"],
    )

    expect(home_page.logout_link).not_to_be_visible()
    expect(login_page.login_button).to_be_visible()

    if scenario["category"] == "invalid_credentials":
        expected_error = expected_messages["authentication"]["invalid_credentials"]
        expect(login_page.form_error).to_have_text(expected_error)

    elif scenario["category"] == "missing_username":
        expected_error = expected_messages["authentication"]["missing_username"]
        expect(login_page.username_error).to_have_text(expected_error)

    elif scenario["category"] == "missing_password":
        expected_error = expected_messages["authentication"]["missing_password"]
        expect(login_page.password_error).to_have_text(expected_error)

    elif scenario["category"] == "missing_both":
        expect(login_page.username_error).to_have_text(
            expected_messages["authentication"]["missing_username"]
        )
        expect(login_page.password_error).to_have_text(
            expected_messages["authentication"]["missing_password"]
        )

    else:
        raise ValueError(f"Unknown login scenario category: {scenario['category']}")