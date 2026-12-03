"""A slot's tick box is the whole strip at the left of its cell, so a finger need not find the box.

Found by measuring every page on a phone: the roster's tick boxes were 18 px, under the 44 px a
finger can hit. The strip is a label holding the box, 44 px wide and the cell's height
(static/css/roster.css). Tapping the strip away from the box ticks it and opens nothing; tapping
the slot's words beside it still opens the slot. Chromium only: what is measured is the layout,
the same in every engine.
"""

import pytest
from playwright.sync_api import expect, sync_playwright
from test_axe import ACCOUNTS, sign_in  # the sweep lives beside this file

pytestmark = pytest.mark.django_db(transaction=True)


def test_the_strip_beside_a_slot_ticks_it_and_the_words_open_it(live_server):
    from apps.events.models import Event

    ev = Event.objects.order_by("pk").first()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 390, "height": 844})
        sign_in(page, live_server.url, ACCOUNTS["member"])
        page.goto(f"{live_server.url}/events/{ev.pk}/")
        strip = page.locator(".roster .r-cell > .pick:has(input[name=slots]:enabled)").first
        box = strip.locator("input")
        expect(box).not_to_be_checked()

        strip.scroll_into_view_if_needed()
        area = strip.bounding_box()
        assert area["width"] >= 44 and area["height"] >= 44, area
        # Low on the strip, well away from the box at its top.
        page.mouse.click(area["x"] + 4, area["y"] + area["height"] - 6)
        expect(box).to_be_checked()
        expect(page.locator("#slot-dialog")).not_to_be_visible()

        # The slot's words, just past the strip, open the slot as before.
        link = strip.locator("xpath=following-sibling::a[contains(@class,'slot-link')]")
        words = link.bounding_box()
        page.mouse.click(area["x"] + area["width"] + 8, words["y"] + words["height"] / 2)
        expect(page.locator("#slot-dialog")).to_be_visible()
        browser.close()
