"""The small page scripts of static/js/app.js that no other browser test reaches: the copy
button, the sidebar's rail and drawer, fields shown while a box is ticked or a choice is made,
the roster's count of ticked slots, the role choice of a slot's override, a field that follows
another and its tag, and "select every".

Each is checked as a person meets it, and the pages that hide something by script are read once
more with JavaScript off, where everything has to be there (TR-4).
"""

import pytest
from playwright.sync_api import expect, sync_playwright
from test_axe import ACCOUNTS, DESKTOP, PHONE, sign_in  # the sweep lives beside this file

pytestmark = pytest.mark.django_db(transaction=True)


def _event_pk():
    from apps.events.models import Event

    return Event.objects.order_by("pk").values_list("pk", flat=True).first()


def test_copy_puts_the_text_on_the_clipboard_and_says_so(live_server):
    """Chromium only: it is the engine that lets a test grant and read the clipboard."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(
            viewport=DESKTOP, permissions=["clipboard-read", "clipboard-write"]
        )
        page = ctx.new_page()
        sign_in(page, live_server.url, ACCOUNTS["member"])
        page.goto(live_server.url + "/events/mine/")
        button = page.locator('[data-copy="#feed-url"]')
        label = button.inner_text()
        button.click()
        expect(button).to_have_text("Copied")
        expect(page.locator("#said")).to_have_text("Copied")  # the live region speaks it
        shown = page.eval_on_selector("#feed-url", "e => e.value || e.textContent")
        assert shown.startswith("http"), shown
        assert page.evaluate("navigator.clipboard.readText()") == shown
        expect(button).to_have_text(label, timeout=4000)  # and the label comes back
        browser.close()


def test_the_rail_is_remembered_and_says_which_way_it_is(live_server, engine):
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport=DESKTOP)
        sign_in(page, live_server.url, ACCOUNTS["member"])
        page.goto(live_server.url + "/events/")
        toggle = page.locator("#nav-toggle")
        expect(toggle).to_have_attribute("aria-pressed", "false")
        toggle.click()
        expect(page.locator("html")).to_have_attribute("data-nav", "rail")
        expect(toggle).to_have_attribute("aria-pressed", "true")
        expect(toggle).to_have_attribute("aria-label", "Expand the menu")
        page.goto(live_server.url + "/events/mine/")  # another page draws as it was left
        expect(page.locator("html")).to_have_attribute("data-nav", "rail")
        expect(page.locator("#nav-toggle")).to_have_attribute("aria-pressed", "true")
        page.locator("#nav-toggle").click()
        assert page.locator("html").get_attribute("data-nav") is None
        expect(page.locator("#nav-toggle")).to_have_attribute(
            "aria-label", "Collapse the menu to icons"
        )
        browser.close()


def test_the_drawer_opens_takes_focus_and_gives_it_back(live_server, engine):
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport=PHONE)
        sign_in(page, live_server.url, ACCOUNTS["member"])
        page.goto(live_server.url + "/events/")
        opener, nav, backdrop = (page.locator(s) for s in ("#menu-open", "#sidenav", "#backdrop"))
        expect(opener).to_have_attribute("aria-expanded", "false")
        expect(backdrop).to_be_hidden()

        opener.click()
        expect(nav).to_have_class("sidenav open")
        expect(opener).to_have_attribute("aria-expanded", "true")
        expect(page.locator("#menu-close")).to_be_focused()
        expect(backdrop).to_be_visible()

        page.keyboard.press("Escape")
        expect(nav).to_have_class("sidenav")
        expect(opener).to_have_attribute("aria-expanded", "false")
        expect(opener).to_be_focused()
        expect(backdrop).to_be_hidden()

        opener.click()
        page.locator("#menu-close").click()
        expect(nav).to_have_class("sidenav")
        opener.click()
        # The backdrop is what shows beside the drawer: a tap there closes it.
        page.mouse.click(PHONE["width"] - 10, PHONE["height"] / 2)
        expect(nav).to_have_class("sidenav")
        expect(opener).to_be_focused()
        browser.close()


def test_a_field_shows_while_its_box_is_ticked_or_its_choice_is_made(live_server, engine):
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport=DESKTOP)
        sign_in(page, live_server.url, ACCOUNTS["sysadmin"])
        # A box: the guardian's address, asked only for a member under 18.
        page.goto(live_server.url + "/me/invitations/")
        guardian = page.locator("#id_guardian_email")
        expect(guardian).to_be_hidden()
        page.check("#id_is_minor")
        expect(guardian).to_be_visible()
        page.uncheck("#id_is_minor")
        expect(guardian).to_be_hidden()
        # A choice: the graduation fields, asked only of a student.
        page.goto(live_server.url + "/me/edit/")
        year = page.locator("#id_graduation_year")
        page.select_option("#id_category", "student")
        expect(year).to_be_visible()
        other = page.eval_on_selector(
            "#id_category", "s => [...s.options].find(o => o.value && o.value !== 'student').value"
        )
        page.select_option("#id_category", other)
        expect(year).to_be_hidden()
        browser.close()


def test_without_javascript_nothing_is_hidden(live_server, engine):
    ev = _event_pk()
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_context(java_script_enabled=False, viewport=PHONE).new_page()
        sign_in(page, live_server.url, ACCOUNTS["sysadmin"])
        page.goto(live_server.url + "/me/invitations/")
        expect(page.locator("#id_guardian_email")).to_be_visible()
        # No drawer to open: the menu's links are on the page, and the button that would open it is not.
        expect(page.locator("#sidenav").get_by_role("link", name="Events")).to_be_visible()
        expect(page.locator("#menu-open")).to_be_hidden()
        page.goto(live_server.url + "/me/edit/")
        expect(page.locator("#id_graduation_year")).to_be_visible()
        page.goto(f"{live_server.url}/events/{ev}/")
        expect(page.locator("#bulk-bar")).to_be_visible()  # its buttons work on what is ticked
        browser.close()


def test_the_roster_counts_what_is_ticked(live_server, engine):
    ev = _event_pk()
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport=DESKTOP)
        sign_in(page, live_server.url, ACCOUNTS["officer"])
        page.goto(f"{live_server.url}/events/{ev}/")
        bar, count = page.locator("#bulk-bar"), page.locator("#bulk-bar [data-count]")
        boxes = page.locator('#roster-form input[name="slots"]')
        expect(bar).not_to_have_class("bulkbar active")
        boxes.first.check()
        expect(count).to_have_text("1")
        expect(bar).to_have_class("bulkbar active")
        boxes.first.uncheck()
        expect(count).to_have_text("0")
        expect(bar).not_to_have_class("bulkbar active")

        # A day's box ticks that day's slots and no other's.
        day_box = page.locator("[data-select-day]").first
        day = day_box.get_attribute("data-select-day")
        of_day = page.locator(f'#roster-form input[name="slots"][data-day="{day}"]')
        day_box.check()
        assert of_day.count() and of_day.count() < boxes.count()
        expect(count).to_have_text(str(of_day.count()))
        assert page.locator('#roster-form input[name="slots"]:checked').count() == of_day.count()
        day_box.uncheck()
        expect(count).to_have_text("0")

        # A captain's "select every slot" ticks all of them, and each day's box with them.
        page.locator("[data-select-all]").check()
        expect(count).to_have_text(str(boxes.count()))
        expect(day_box).to_be_checked()
        browser.close()


def test_a_slots_override_is_written_for_the_role_chosen(live_server, engine):
    """The fields are named after the role, so a change of role has to rename them: left alone,
    every override was saved against the first role."""
    ev = _event_pk()
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport=DESKTOP)
        sign_in(page, live_server.url, ACCOUNTS["officer"])
        page.goto(f"{live_server.url}/events/{ev}/")
        page.locator("a[data-slot]").first.click()
        dialog = page.locator("#slot-dialog")
        expect(dialog).to_be_visible()
        dialog.locator(".htmx-added, .htmx-settling").first.wait_for(state="detached")
        dialog.get_by_role("link", name="Manage").click()  # the override is on the Manage tab
        select = dialog.locator("[data-role-select]")
        expect(select).to_be_visible()
        roles = select.evaluate("s => [...s.options].map(o => o.value)")
        assert len(roles) > 1, roles
        select.select_option(roles[1])
        # The boxes start from the rule the event applies to that role.
        rule = select.evaluate("s => JSON.parse(s.selectedOptions[0].dataset.rule)")
        ticked = select.evaluate(
            "s => [...s.form.querySelectorAll('[data-role-field=cat]:checked')].map(e => e.value)"
        )
        assert sorted(ticked) == sorted(rule.get("categories") or []), (ticked, rule)
        browser.close()


def test_a_setup_slot_follows_the_slot_length_until_it_is_given_its_own(live_server, engine):
    from apps.events.models import SignUp

    ev = _event_pk()
    # With sign-ups the generator only fills empty hours and asks for no setup slots.
    SignUp.objects.filter(slot__position__location__event_id=ev).delete()
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport=DESKTOP)
        sign_in(page, live_server.url, ACCOUNTS["officer"])
        page.goto(f"{live_server.url}/events/{ev}/slots/generate/")
        setup, breakdown = page.locator("#id_setup_minutes"), page.locator("#id_breakdown_minutes")
        tag = page.locator('[data-default-tag-for="id_setup_minutes"]')
        expect(tag).to_be_visible()
        page.fill("#id_minutes", "90")
        expect(setup).to_have_value("90")
        expect(breakdown).to_have_value("90")
        expect(tag).to_be_visible()  # still the same as a slot

        setup.fill("30")  # its own length: the tag goes, and the server is told
        expect(tag).to_be_hidden()
        expect(page.locator('[name="setup_minutes_edited"]')).to_have_value("1")
        page.fill("#id_minutes", "120")
        expect(setup).to_have_value("30")
        expect(breakdown).to_have_value("120")  # the untouched one keeps following
        expect(page.locator('[name="breakdown_minutes_edited"]')).to_have_value("")
        browser.close()


def test_select_every_ticks_the_signatures_of_its_form(live_server, engine):
    from apps.accounts.models import User
    from apps.credentials.models import AgreementTemplate, SignedAgreement

    template = AgreementTemplate.objects.exclude(credential=None).first()
    for address in (ACCOUNTS["member"], ACCOUNTS["officer"]):
        user = User.objects.by_address(address).get()
        SignedAgreement.objects.filter(user=user, template=template).delete()
        SignedAgreement.objects.create(
            user=user, template=template, credential=template.credential, signer_name=str(user)
        )
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport=DESKTOP)
        sign_in(page, live_server.url, ACCOUNTS["advisor"])
        page.goto(live_server.url + "/credentials/approvals/")
        boxes = page.locator('input[name="pick"]')
        assert boxes.count() >= 2
        page.check("[data-check-all]")
        assert page.locator('input[name="pick"]:checked').count() == boxes.count()
        page.uncheck("[data-check-all]")
        assert page.locator('input[name="pick"]:checked').count() == 0
        browser.close()


def test_the_closed_drawer_is_out_of_the_tab_order(live_server, engine):
    """Off the screen is not out of reach: Tab went through every link of the closed menu, and
    for ten presses nothing on the page showed where the keyboard was."""
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport=PHONE)
        sign_in(page, live_server.url, ACCOUNTS["member"])
        page.goto(live_server.url + "/events/")
        if engine == "webkit":  # Safari tabs to links only with Option held, by its own default
            tab = "Alt+Tab"
        else:
            tab = "Tab"
        inside = "!!document.activeElement.closest('#sidenav')"
        page.locator("#menu-open").focus()
        for _ in range(4):
            page.keyboard.press(tab)
            assert not page.evaluate(inside), page.evaluate("document.activeElement.outerHTML")
        # Opened, it is reachable as before, and closed again it is gone again.
        page.locator("#menu-open").click()
        expect(page.locator("#menu-close")).to_be_focused()
        page.keyboard.press(tab)
        assert page.evaluate(inside)
        page.keyboard.press("Escape")
        expect(page.locator("#menu-open")).to_be_focused()
        expect(page.locator("#sidenav")).to_be_hidden()  # once it has slid away
        page.keyboard.press(tab)
        page.keyboard.press(tab)
        assert not page.evaluate(inside), page.evaluate("document.activeElement.outerHTML")
        browser.close()


READ_CLIPBOARD = """async () => {
  const out = {};
  for (const item of await navigator.clipboard.read())
    for (const type of item.types) out[type] = await (await item.getType(type)).text();
  return out;
}"""


def test_copying_an_announcement_keeps_its_links(live_server):
    """Pasted into a mail program, the body keeps "Sign up here" as a link and its list as a
    list; a plain-text field still gets the words. Chromium only, as the copy test above."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(
            viewport=DESKTOP, permissions=["clipboard-read", "clipboard-write"]
        )
        page = ctx.new_page()
        sign_in(page, live_server.url, ACCOUNTS["officer"])
        page.goto(live_server.url + "/announce/")
        page.get_by_label("Subject").fill("Field Day")
        page.wait_for_function(
            "window.tinymce && tinymce.activeEditor && tinymce.activeEditor.initialized"
        )
        page.evaluate(
            """tinymce.activeEditor.setContent('<p><a href="https://example.org/signup">Sign up here</a></p><ul><li>Bring a pen</li></ul>')"""
        )
        page.get_by_role("button", name="Give me the addresses instead").click()
        button = page.locator('[data-copy="#body"]')
        button.click()
        expect(button).to_have_text("Copied")
        got = page.evaluate(READ_CLIPBOARD)
        browser.close()
    assert 'href="https://example.org/signup"' in got.get("text/html", ""), got
    assert "<li>" in got["text/html"], got
    assert "Sign up here" in got.get("text/plain", ""), got
    assert "<" not in got["text/plain"], got
