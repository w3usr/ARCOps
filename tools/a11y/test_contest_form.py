"""Contest details in a real browser: a refused save swaps back in place with everything typed and
the error beside its field, and a javascript: address is never a link on the event page."""

import pytest
from playwright.sync_api import expect, sync_playwright
from test_axe import ACCOUNTS, sign_in  # the sweep lives beside this file

pytestmark = pytest.mark.django_db(transaction=True)


def _contest_event():
    from apps.events.models import Event

    ev = Event.objects.order_by("pk").first()
    ev.type = "contest"
    ev.contest_fields = {}
    ev.calendar_ref = None
    ev.save()
    return ev


def test_a_refused_save_comes_back_in_place_with_everything_typed(live_server, engine):
    ev = _contest_event()
    url = f"{live_server.url}/events/{ev.pk}/manage/contest/"
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        sign_in(page, live_server.url, ACCOUNTS["officer"])
        page.goto(url)
        page.evaluate("window.__kept = true")  # gone if the page reloads
        page.fill("#cf-ref", "4321")
        page.fill("#cf-exchange", "RST + serial")
        page.fill("#cf-log_upload_url", "javascript:alert(1)")
        page.fill("#cf-log_email", "logs@contest")  # the browser's type=email lets this through
        page.get_by_role("button", name="Save contest details").click()
        expect(page.get_by_text("Must be an e-mail address.")).to_be_visible()
        expect(
            page.get_by_text("Must be a web address starting with http:// or https://.")
        ).to_be_visible()
        expect(page.locator("#cf-ref")).to_have_value("4321")
        expect(page.locator("#cf-exchange")).to_have_value("RST + serial")
        expect(page.locator("#cf-log_upload_url")).to_have_value("javascript:alert(1)")
        expect(page.locator("#cf-log_email")).to_have_value("logs@contest")
        assert page.evaluate("window.__kept === true")
        assert page.url == url
        browser.close()
    ev.refresh_from_db()
    assert ev.contest_fields == {} and ev.calendar_ref is None


def test_a_stored_javascript_address_is_text_on_the_event_page(live_server, engine):
    ev = _contest_event()
    ev.contest_fields = {
        "log_upload_url": "javascript:alert(1)",  # as saved before contest_save checked it
        "log_email": "logs@example.org",
    }
    ev.save()
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        dialogs = []
        page.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
        sign_in(page, live_server.url, ACCOUNTS["officer"])
        page.goto(f"{live_server.url}/events/{ev.pk}/")
        page.get_by_text("Contest details").click()  # the <details> summary
        expect(page.get_by_text("javascript:alert(1)")).to_be_visible()
        expect(page.locator('a[href^="javascript:" i]')).to_have_count(0)
        page.get_by_text("javascript:alert(1)").click()
        assert dialogs == []
        browser.close()


def test_without_javascript_a_refused_save_comes_back_with_everything_typed(live_server, engine):
    ev = _contest_event()
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        ctx = browser.new_context(
            java_script_enabled=False, viewport={"width": 1280, "height": 900}
        )
        page = ctx.new_page()
        sign_in(page, live_server.url, ACCOUNTS["officer"])
        page.goto(f"{live_server.url}/events/{ev.pk}/manage/contest/")
        page.fill("#cf-exchange", "RST + serial")
        page.fill("#cf-log_upload_url", "javascript:alert(1)")
        page.get_by_role("button", name="Save contest details").click()
        page.wait_for_url(f"{live_server.url}/events/{ev.pk}/contest/")
        expect(
            page.get_by_text("Must be a web address starting with http:// or https://.")
        ).to_be_visible()
        expect(page.locator("#cf-exchange")).to_have_value("RST + serial")
        expect(page.locator("#cf-log_upload_url")).to_have_value("javascript:alert(1)")
        browser.close()
    ev.refresh_from_db()
    assert ev.contest_fields == {}
