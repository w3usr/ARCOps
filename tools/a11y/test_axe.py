"""
FR-117, TR-36: axe-core over every page of the seeded demo, as each kind of account, at desktop
and phone width. A violation at the serious or critical level fails; so does a page that scrolls
sideways at either width (FR-95). The pages come from the demo data, so a new page is covered by
adding it to PAGES below (or to seed_demo when it needs a record to exist).

Run: `playwright install chromium firefox webkit` once, then `pytest tools/a11y -o addopts=""`.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.django_db(transaction=True)

AXE = (Path(__file__).parent / "axe.min.js").read_text(encoding="utf-8")
PASSWORD = "demo-password-please-change"  # noqa: S105  (the public demo password of seed_demo)
PHONE = {"width": 390, "height": 844}
DESKTOP = {"width": 1280, "height": 900}
FAIL_ON = {"moderate", "serious", "critical"}
# Rules that do not apply to a server-rendered page checked in a headless browser, or that axe
# reports for third-party widgets outside our control. Keep this list short and explained.
DISABLED_RULES = {
    "region": "the skip link and banners sit outside a landmark by design",
}


def anonymous_pages() -> list[tuple[str, int]]:
    """The pages a person reaches signed out, most of them from a link in a message, each with
    the status it should answer: a live link's page, and the page its dead or spent link shows."""
    from datetime import timedelta

    from django.utils import timezone

    from apps.accounts import addresses, entry
    from apps.accounts.models import EntryLink, Invitation, User
    from apps.comms import announce
    from apps.events.models import SignUp
    from apps.events.services import notify
    from config.urls import HELP_TOPICS

    ada = User.objects.by_address("ada@example.org").get()
    member = User.objects.by_address("cy@example.org").get()
    former = User.objects.by_address("gus@example.org").get()
    class_link = EntryLink.objects.filter(kind=EntryLink.Kind.CLASS).first()
    community = entry.create_link(
        ada,
        label="Field Day visitors",
        kind=EntryLink.Kind.COMMUNITY,
        expires_at=timezone.now() + timedelta(days=30),
    )
    invitation = Invitation.objects.create(
        email="new.member@example.org",
        category="student",
        issued_by=ada,
        expires_at=timezone.now() + timedelta(days=14),
    )
    expired_link = entry.create_link(
        ada, label="Last year's visitors", kind=EntryLink.Kind.COMMUNITY, expires_at=timezone.now()
    )
    expired_invitation = Invitation.objects.create(
        email="late.member@example.org",
        category="student",
        issued_by=ada,
        expires_at=timezone.now() - timedelta(days=1),
    )
    su = SignUp.objects.filter(user=member).first()
    return [
        ("/accounts/login/", 200),
        ("/privacy/", 200),
        ("/acknowledgments/", 200),
        ("/help/", 200),
        *((f"/help/{t}/", 200) for t in HELP_TOPICS),
        ("/accounts/password/reset/", 200),
        (f"/join/{class_link.token}/form/", 200),
        (f"/mentors/{community.token}/", 200),
        (f"/me/invite/{invitation.token}/", 200),
        (f"/join/return/{entry.return_token(former, class_link)}/", 200),
        (f"/verify/{entry.verification_token(member)}/", 200),
        (f"/verify-address/{addresses.token(member, member.email)}/", 200),
        (f"/events/confirm/{notify.confirm_token(su)}/", 200),
        (f"/events/cannot/{notify.confirm_token(su, 'cannot')}/", 200),
        (f"/unsubscribe/{announce.unsubscribe_token(member)}/", 200),
        # The same pages from a link that no longer works.
        (f"/join/{expired_link.token}/form/", 410),
        (f"/mentors/{expired_link.token}/", 410),
        (f"/me/invite/{expired_invitation.token}/", 410),
        ("/join/return/not-a-link/", 410),
        ("/verify/not-a-link/", 410),
        ("/verify-address/not-a-link/", 410),
        ("/events/confirm/not-a-link/", 410),
        ("/unsubscribe/not-a-link/", 410),
        ("/no-such-page/", 404),
    ]


def pages_for(role: str) -> list[str]:
    """Every distinct page a person of this role can reach, from the demo data."""
    from apps.accounts.models import User
    from apps.comms.models import MessageTemplate
    from apps.credentials.models import AgreementTemplate
    from apps.events.models import Event, SignUp, Slot, Waitlist

    ev = Event.objects.order_by("pk").first()
    slot = (
        Slot.objects.filter(position__location__event=ev, kind="operating")
        .order_by("start")
        .first()
    )
    member = User.objects.by_address("cy@example.org").get()
    minor_su = SignUp.objects.filter(user__under_18=True).first()
    common = [
        "/",
        "/me/",  # forwards to your own member page, which is the profile
        "/me/edit/",
        "/events/mine/",
        "/me/messages/",
        "/events/",
        "/events/leaderboard/",
        f"/events/{ev.pk}/",
        f"/events/{ev.pk}/slot/{slot.pk}/",
        "/credentials/agreements/",
        "/credentials/computer-password/",
        "/privacy/",
        "/help/",
    ]
    if role == "minor":
        # A member under 18 reads their profile; the guardian edits it while acting (§2.4).
        return [u for u in common if u != "/me/edit/"]
    if role == "member":
        return common
    if role == "guardian":
        return common + ([f"/events/signup/{minor_su.pk}/adults/"] if minor_su else [])
    officer = [
        *(
            f"/events/{ev.pk}/manage/{t}/"
            for t in (
                "details",
                "span",
                "locations",
                "slots",
                "publish",
                "rules",
                "contest",
                "kbyg",
            )
        ),  # Manage as steps
        *(
            f"/events/{ev.pk}/{f}/"
            for f in (
                "span",
                "locations/add",
                f"locations/{ev.locations.first().pk}/edit",
                f"positions/{slot.position_id}/edit",
                "captains/add",
                "slots/generate",
                "slots/add",
                "openings/add",
                "details",
                f"locations/{ev.locations.first().pk}/positions/add",
            )
        ),  # forms
        f"/events/signup/{SignUp.objects.filter(slot__position__location__event=ev).first().pk}/remove/",
        # The sign-in library's own pages for an account.
        "/accounts/password/change/",
        "/accounts/reauthenticate/",
        "/accounts/2fa/",
        "/accounts/logout/",
        f"/events/{ev.pk}/announce/",
        "/events/new/",
        "/events/health/",
        f"/events/{ev.pk}/participation/",
        f"/events/{ev.pk}/log/",
        "/announce/",
        "/announcements/",
        "/me/invitations/",
        "/me/entry-links/",
        "/members/",
        f"/members/{member.pk}/",
        f"/members/{member.pk}/edit/",
        "/members/roster/",
        "/members/hours/",
        "/credentials/access-rosters/",
        "/ops/outbox/",
    ]
    if role == "officer":
        return common + officer
    tpl = MessageTemplate.objects.order_by("pk").first()
    agreement = AgreementTemplate.objects.filter(is_current=True).order_by("pk").first()
    advisor = ["/credentials/approvals/", "/members/?archived=yes"]
    if role == "advisor":
        # The demo puts this advisor on a waiting list; the offer is theirs alone.
        offer = Waitlist.objects.filter(
            user=User.objects.by_address("dee@example.org").get()
        ).first()
        return common + officer + advisor + [f"/events/waitlist/{offer.pk}/accept/"]
    sysadmin = [
        "/me/level/",  # only a sysadmin has levels at all (TR-43)
        "/ops/status/",
        "/ops/components/",
        "/ops/settings/",
        "/ops/groups/",
        "/ops/templates/",
        f"/ops/templates/{tpl.key}/" if tpl else "/ops/templates/",
        "/ops/agreements/",
        f"/ops/agreements/{agreement.key}/" if agreement else "/ops/agreements/new/",
        "/ops/lists/categories/",
        "/ops/lists/categories/student/",  # in use: the refusal, not the button
        "/ops/lists/categories/new/",
        "/ops/lists/positions/",
        "/ops/lists/positions/president/",
        "/ops/lists/positions/new/",
        "/ops/lists/roles/",
        "/ops/lists/roles/operator/",
        "/ops/lists/roles/new/",
        "/ops/lists/kinds/",
        "/ops/lists/kinds/setup/",
        "/ops/lists/kinds/new/",
        "/ops/lists/credentials/",
        "/ops/lists/credentials/station_access/",
        "/ops/lists/credentials/new/",
        "/credentials/computer-password/manage/",
    ]
    return common + officer + advisor + sysadmin


ACCOUNTS = {
    "signed-out": None,
    "member": "cy@example.org",
    "officer": "ben@example.org",
    "advisor": "dee@example.org",
    "sysadmin": "ada@example.org",
    "guardian": "pat@example.org",
    "minor": "kim@example.org",
}
# The accounts the demo gives no IT access, so the computer password page refuses them.
NO_IT_ACCESS = {"member", "guardian", "minor"}


def sign_in(page, base, email, raise_level: bool = False):
    page.goto(f"{base}/accounts/login/")
    page.fill("input[name=login]", email)
    page.fill("input[name=password]", PASSWORD)
    page.click("form button[type=submit], form input[type=submit]")
    # Wait for the redirect itself: "networkidle" can arrive before it in WebKit, which failed a
    # sign-in that had worked (CI on 1c9d6ed).
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

    try:
        page.wait_for_url(lambda url: "/accounts/login" not in url, timeout=15_000)
    except PlaywrightTimeoutError:
        pass
    page.wait_for_load_state("networkidle")
    assert "/accounts/login" not in page.url, f"sign-in failed for {email}"
    if raise_level:
        # A sysadmin signs in acting at the club's everyday level, so the sysadmin pages are not
        # theirs until they step up (apps/accounts/acting.py). Stepping up is itself a page worth
        # checking, and doing it here is the only way the pages behind it can be.
        page.goto(f"{base}/me/level/")
        page.check("#v-sysadmin")
        # By name, because "form button[type=submit]" also matches Sign out in the sidebar, and
        # the first match at phone width is off screen inside the collapsed menu. Each click waits
        # for its own navigation, for the reason the sign-in does (CI on 648a200).
        with page.expect_navigation():
            page.get_by_role("button", name="Act at this level").click()
        page.wait_for_load_state("networkidle")
        if "/accounts/reauthenticate" in page.url:
            # The sign-in library asks who this is before the level rises, and takes a passkey
            # as readily as a password. A browser cannot offer one here, so the
            # password it is; the sign-in a moment ago usually means nothing is asked at all.
            page.fill("input[type=password]", PASSWORD)
            with page.expect_navigation():
                page.get_by_role("button", name="Confirm").click()
            page.wait_for_load_state("networkidle")
            page.goto(f"{base}/me/level/")
            page.wait_for_load_state("networkidle")
        assert "/accounts/login" not in page.url, "the step-up signed us out"


def audit(page) -> list[dict]:
    page.add_script_tag(content=AXE)
    result = page.evaluate(
        """async (disabled) => await axe.run(document, {
            runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'best-practice'] },
            rules: Object.fromEntries(disabled.map((r) => [r, { enabled: false }])),
        })""",
        list(DISABLED_RULES),
    )
    return [v for v in result["violations"] if v["impact"] in FAIL_ON]


def describe(url: str, width: int, violations: list[dict]) -> str:
    lines = [f"{url} at {width}px:"]
    for v in violations:
        targets = "; ".join(",".join(n["target"]) for n in v["nodes"][:3])
        lines.append(
            f"  [{v['impact']}] {v['id']}: {v['help']} ({len(v['nodes'])} node(s): {targets})"
        )
    return "\n".join(lines)


@pytest.mark.parametrize("role", list(ACCOUNTS))
def test_every_page_passes_axe_and_fits_a_phone(live_server, engine, role):
    from playwright.sync_api import sync_playwright

    base = live_server.url
    email = ACCOUNTS[role]
    # Every page answers 200 but one refusal, itself a page someone reads: the computer password
    # for an account without IT access. Any other refusal is a permission broken, and a missing
    # page a broken list.
    urls = (
        anonymous_pages()
        if email is None
        else [
            (u, 403 if u == "/credentials/computer-password/" and role in NO_IT_ACCESS else 200)
            for u in pages_for(role)
        ]
    )
    failures: list[str] = []
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        for viewport in (DESKTOP, PHONE):
            ctx = browser.new_context(viewport=viewport)
            page = ctx.new_page()
            if email:
                sign_in(page, base, email, raise_level=role == "sysadmin")
            for url, want in urls:
                r = page.goto(f"{base}{url}")
                assert r is not None and r.status == want, (
                    f"{url} answered {r.status if r else 'nothing'} for {role}, not {want}"
                )
                page.wait_for_load_state("networkidle")
                # At either width: the officer's directory fit a phone, where tables stack, and
                # scrolled sideways at 1280px.
                wide = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                if wide:
                    failures.append(f"{url} at {viewport['width']}px scrolls sideways (FR-95)")
                if not page.evaluate("typeof htmx === 'object'"):
                    failures.append(f"{url} at {viewport['width']}px did not load htmx")
                bad = audit(page)
                if bad:
                    failures.append(describe(url, viewport["width"], bad))
            ctx.close()
        browser.close()
    assert not failures, "\n\n".join(failures)


def test_a_deliberate_violation_is_caught(live_server, engine):
    """The check must be able to fail: an unlabelled input on a synthetic page is reported."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page()
        page.goto(f"{live_server.url}/privacy/")
        page.evaluate(
            "document.querySelector('main').insertAdjacentHTML('beforeend', '<form><input type=text name=x></form>')"
        )
        bad = audit(page)
        browser.close()
    assert any(v["id"] == "label" for v in bad), json.dumps([v["id"] for v in bad])
