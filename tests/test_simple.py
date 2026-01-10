from playwright.sync_api import Page


def test_google_title(page: Page):
    # Open Google
    page.goto("https://www.google.com")

    # Get page title
    title = page.title()

    print("Google page title:", title)

    # Assertion
    assert "Google" in title
