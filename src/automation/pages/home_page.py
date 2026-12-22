from playwright.sync_api import Page


class HomePage:
    """Page Object representing the authenticated ParaBank homepage."""

    def __init__(self, page: Page) -> None:
        self.page = page

        # Locators
        self.logout_link = page.get_by_role("button", name="Log Out")