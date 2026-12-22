from playwright.sync_api import Page


class LoginPage:
    """Page Object representing the Harbourfield Bank login page."""

    def __init__(self, page: Page) -> None:
        self.page = page

        # Form controls
        self.username_input = page.locator('input[name="username"]')
        self.password_input = page.locator('input[name="password"]')
        self.login_button = page.get_by_role("button", name="Log in")

        # Validation messages
        self.form_error = page.locator("#form-error")
        self.username_error = page.locator("#username-error")
        self.password_error = page.locator("#password-error")

    def login(self, username: str, password: str) -> None:
        """Submit the login form with the provided credentials."""
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()