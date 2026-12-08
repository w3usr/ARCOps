"""An agreement's draft, through the page (A53): Save draft keeps members on the published
version, the page opens on the draft, and discarding it confirms in a dialog that passes axe."""

import pytest
from playwright.sync_api import expect, sync_playwright
from test_axe import ACCOUNTS, audit, describe, sign_in  # the sweep lives beside this file

pytestmark = pytest.mark.django_db(transaction=True)


def test_a_draft_is_saved_shown_and_discarded(live_server, engine):
    from apps.credentials.models import AgreementTemplate

    key = AgreementTemplate.objects.filter(is_current=True).order_by("pk").first().key
    url = f"{live_server.url}/ops/agreements/{key}/"
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        sign_in(page, live_server.url, ACCOUNTS["sysadmin"], raise_level=True)
        page.goto(url)
        page.get_by_label("Title").fill("A drafted title")
        page.get_by_role("button", name="Save draft").click()
        expect(page.get_by_text("Members see version 1 until it is published")).to_be_visible()
        expect(page.get_by_label("Title")).to_have_value("A drafted title")
        found = audit(page)
        assert not found, describe(url, 1280, found)

        button = page.get_by_role("button", name="Discard the draft")
        dialog = page.get_by_role("dialog", name="Discard the draft?")
        button.click()
        expect(dialog).to_be_visible()
        found = audit(page)
        assert not found, describe(url + " (discard dialog)", 1280, found)
        dialog.get_by_role("button", name="Discard the draft").click()
        expect(page.get_by_text("Draft discarded.")).to_be_visible()
        expect(page.get_by_label("Title")).not_to_have_value("A drafted title")
        browser.close()
