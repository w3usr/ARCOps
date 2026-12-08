"""Leaving a member's edit page with a form changed asks first (static/js/app.js).

The page holds many forms, each saving only its own fields. Found in a review: a member changed
their first name, pressed Save notification settings, read "Done: Notification settings saved"
and lost the name. Measured in a real browser, because only a real navigation raises the prompt.
Chromium only: how a browser offers a "leave this page?" prompt to an automated test differs by
engine, and the script under test is the same in all three.
"""

from playwright.sync_api import sync_playwright
from test_axe import ACCOUNTS, sign_in  # the sweep lives beside this file


def _edit_page(live_server):
    p = sync_playwright().start()
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 390, "height": 844})
    sign_in(page, live_server.url, ACCOUNTS["member"])
    page.goto(live_server.url + "/me/edit/")
    prompts = []
    page.on("dialog", lambda d: (prompts.append(d.type), d.dismiss()))
    return p, browser, page, prompts


def test_another_forms_save_asks_before_a_changed_name_is_lost(live_server):
    p, browser, page, prompts = _edit_page(live_server)
    try:
        where = page.url
        page.fill("#id_first_name", "Changed")
        page.click("text=Save notification settings")
        page.wait_for_timeout(500)
        assert prompts == ["beforeunload"], prompts
        # Staying keeps the page and what was typed.
        assert page.url == where
        assert page.input_value("#id_first_name") == "Changed"
    finally:
        browser.close()
        p.stop()


def test_done_and_a_box_left_ticked_ask_too(live_server):
    """The review's other two cases: Done with a name changed, and a notification box ticked
    then the details' Save."""
    p, browser, page, prompts = _edit_page(live_server)
    try:
        where = page.url
        page.fill("#id_first_name", "Changed")
        page.click("text=Done")
        page.wait_for_timeout(500)
        assert prompts == ["beforeunload"], prompts
        assert page.url == where
        page.fill("#id_first_name", page.eval_on_selector("#id_first_name", "e => e.defaultValue"))
        prompts.clear()
        box = page.locator('form:has-text("Save notification settings") input[type=checkbox]').first
        box.click()
        page.locator("form:has(#id_first_name) button[type=submit]").first.click()
        page.wait_for_timeout(500)
        assert prompts == ["beforeunload"], prompts
        assert box.is_checked() != box.evaluate("e => e.defaultChecked")
    finally:
        browser.close()
        p.stop()


def test_the_forms_own_save_and_an_unchanged_page_leave_without_asking(live_server):
    p, browser, page, prompts = _edit_page(live_server)
    try:
        page.fill("#id_first_name", "Changed")
        page.fill("#id_first_name", page.eval_on_selector("#id_first_name", "e => e.defaultValue"))
        with page.expect_navigation():
            page.click("text=Done")  # changed and changed back: nothing to lose
        page.goto(live_server.url + "/me/edit/")
        page.fill("#id_first_name", "Changed")
        with page.expect_navigation():
            page.locator("#id_first_name").evaluate("e => e.form.requestSubmit()")
        page.goto(live_server.url + "/me/edit/")
        assert prompts == [], prompts
        assert page.input_value("#id_first_name") == "Changed"
    finally:
        browser.close()
        p.stop()
