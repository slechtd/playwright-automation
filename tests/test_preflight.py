import re

import pytest
from playwright.sync_api import Page, expect


@pytest.mark.preflight
def test_preflight(page: Page) -> None:
    page.goto("/")

    expect(page).to_have_title(re.compile("ParaBank"))
    expect(
        page.get_by_text("Experience the difference", exact=True)
    ).to_be_visible()
