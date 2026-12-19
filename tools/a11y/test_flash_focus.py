"""A flash message takes focus when the page loads (static/js/app.js) and draws no ring or halo.

Found after changing a password with the keyboard: a white band framed the Done message. The
list cleared the focus outline but not the halo :focus-visible draws beside it, and a browser
counts a scripted focus as :focus-visible only when the last input was a key, so a mouse click
never showed it. Measured in a real browser, because only the cascade shows the fault.
"""

from playwright.sync_api import sync_playwright
from test_axe import ACCOUNTS, sign_in  # the sweep lives beside this file

DRAWN = """() => {
    const list = document.activeElement;
    const s = getComputedStyle(list);
    return {focused: list.id, outline: s.outlineStyle, shadow: s.boxShadow};
}"""


def test_a_focused_flash_message_draws_no_ring_after_a_key_press(live_server, engine):
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        sign_in(page, live_server.url, ACCOUNTS["member"])
        page.goto(f"{live_server.url}/me/edit/")
        # Saved with the keyboard, so the page that says "Done" loads after a key press.
        page.get_by_role("button", name="Save notification settings").focus()
        with page.expect_navigation():
            page.keyboard.press("Enter")
        page.wait_for_load_state("networkidle")
        drawn = page.evaluate(DRAWN)
        browser.close()

    assert drawn == {"focused": "messages", "outline": "none", "shadow": "none"}, (
        f"the flash list draws {drawn}"
    )
