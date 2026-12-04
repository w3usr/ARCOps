"""Every kind of control shows its state layer under the pointer (forms.css, "State layers").

The veil is a background-image set in the components layer. A rule in a later layer that writes
the `background` shorthand for the same control wipes it, whatever the selectors, and that is how
the sidebar, the menu buttons and the filter chips lost their hover once the stylesheets moved
into cascade layers. Chromium only: what is measured is the cascade, the same in every engine.
"""

import pytest
from playwright.sync_api import sync_playwright
from test_axe import ACCOUNTS, sign_in  # the sweep lives beside this file

pytestmark = pytest.mark.django_db(transaction=True)

# (width, path, selector): one control of each kind a later layer draws.
CONTROLS = [
    (1280, "/", ".navlist a:not([aria-current])"),  # a sidebar entry
    (1280, "/", ".navlist a[aria-current]"),  # the current one, on its tint
    (390, "/", "#menu-open"),  # the top bar's icon button
    (1280, "/members/", ".filter > summary"),  # a filter's chip
]


def test_each_control_draws_its_veil_on_hover(live_server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        sign_in(page, live_server.url, ACCOUNTS["sysadmin"])
        for width, path, selector in CONTROLS:
            page.set_viewport_size({"width": width, "height": 900})
            page.goto(live_server.url + path)
            control = page.locator(selector).first
            control.hover()
            veil = control.evaluate("e => getComputedStyle(e).backgroundImage")
            assert "gradient" in veil, (width, path, selector, veil)
        browser.close()
