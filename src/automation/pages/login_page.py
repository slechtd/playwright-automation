
from playwright.sync_api import Page


class LoginPage:
    """Page Object representing the ParaBank login page."""

    def __init__(self, page: Page) -> None:
        self.page = page

        # Locators
        self.username_input = page.locator('input[name="username"]')
        self.password_input = page.locator('input[name="password"]')
        self.login_button = page.get_by_role("button", name="Log In")
        self.error_message = page.locator("p.error")

    # Page actions
    def login(self, username: str, password: str) -> None:
        """Submit the login form with the provided credentials."""
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()
