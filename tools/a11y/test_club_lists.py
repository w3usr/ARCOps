"""A list of the club's own on its page (requirements addendum A56): a category is added,
renamed, and removed through a confirmation in a dialog that passes axe."""

import pytest
from playwright.sync_api import expect, sync_playwright
from test_axe import ACCOUNTS, audit, describe, sign_in  # the sweep lives beside this file

pytestmark = pytest.mark.django_db(transaction=True)


def test_a_category_is_added_renamed_and_removed(live_server, engine):
    url = f"{live_server.url}/ops/lists/categories/"
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        sign_in(page, live_server.url, ACCOUNTS["sysadmin"], raise_level=True)
        page.goto(url)
        page.get_by_role("link", name="Add a category").click()
        page.get_by_label("Name").fill("Alumni")
        page.get_by_role("button", name="Add the category").click()
        expect(page.get_by_text("Alumni added.")).to_be_visible()
        page.get_by_role("link", name="Edit Alumni").click()
        page.get_by_label("Name").fill("Alumni and friends")
        page.get_by_role("button", name="Save").click()
        expect(page.get_by_text("Renamed to Alumni and friends.")).to_be_visible()

        page.get_by_role("link", name="Edit Alumni and friends").click()
        page.get_by_role("button", name="Remove Alumni and friends").click()
        dialog = page.get_by_role("dialog", name="Remove Alumni and friends?")
        expect(dialog).to_be_visible()
        found = audit(page)
        assert not found, describe(page.url + " (remove dialog)", 1280, found)
        dialog.get_by_role("button", name="Remove Alumni and friends").click()
        expect(page.get_by_text("Alumni and friends removed.")).to_be_visible()
        browser.close()
