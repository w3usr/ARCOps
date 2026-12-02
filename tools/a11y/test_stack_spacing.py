"""The things in a stack are its gap apart, and only its gap: no margin of their own on top.

Found on Agreements: under a signed agreement, the line with its state and the button to open it
stood three gaps apart, because a paragraph's margins add to a flex gap instead of collapsing.
Measured in a real browser, because the space is a margin and the markup does not show it.
"""

import datetime as dt
import re

import pytest
from playwright.sync_api import sync_playwright
from test_axe import ACCOUNTS, pages_for, sign_in  # the sweep lives beside this file

# The space between each two neighbours drawn in a stack, less the stack's gap. A child with no
# box (display: none, a hidden input) is not drawn and has no neighbour; a fieldset's legend sits
# on its border, outside the stack, and the padding spaces what follows it.
EXTRA = """() => [...document.querySelectorAll('.stack')].filter(s => s.offsetParent).flatMap(s => {
    const gap = parseFloat(getComputedStyle(s).rowGap) || 0;
    const kids = [...s.children].filter(c => c.getClientRects().length && !c.matches('legend'));
    return kids.slice(1).map((c, i) => ({
        between: `${kids[i].tagName.toLowerCase()} / ${c.tagName.toLowerCase()}`,
        text: c.textContent.trim().replace(/\\s+/g, ' ').slice(0, 40),
        extra: Math.round(c.getBoundingClientRect().top - kids[i].getBoundingClientRect().bottom - gap),
    }));
})"""

# Two fields one above the other, the space between them when it is under --space-4: found on
# Settings, where each label sat on the box above it. Fields side by side in a row are left out.
CRAMPED = """() => {
    const least = parseFloat(getComputedStyle(document.body).getPropertyValue('--space-4')) * 16;
    return [...document.querySelectorAll('.field')].filter(f => f.offsetParent).flatMap(f => {
        const prev = f.previousElementSibling;
        if (!prev || !prev.matches('.field') || !prev.offsetParent) return [];
        const above = prev.getBoundingClientRect(), box = f.getBoundingClientRect();
        if (box.top < above.bottom - 1) return [];
        const space = Math.round(box.top - above.bottom);
        return space < least ? [{field: f.querySelector('label')?.textContent.trim().slice(0, 40), space}] : [];
    });
}"""

# The pages where a stack's children carried margins of their own, by the account that reaches them;
# as patterns, because the demo's ids shift with the tests that ran before on the same database.
PAGES = {
    "member": ["/credentials/agreements/", "/me/edit/"],
    "guardian": [r"/events/signup/\d+/adults/"],
    "sysadmin": [
        "/announce/",
        "/credentials/computer-password/manage/",
        r"/events/\d+/announce/",
        r"/events/\d+/manage/slots/",
        r"/events/\d+/slot/\d+/",
        r"/members/\d+/edit/",
        "/ops/settings/",
        "/ops/templates/invitation/",
    ],
}


def sign_every_agreement(email):
    """Approve each agreement that applies to this member, so Agreements shows the signed state."""
    from django.utils import timezone

    from apps.accounts.models import User
    from apps.credentials.models import SignedAgreement
    from apps.credentials.views import _applicable_templates

    user = User.objects.by_address(email).get()
    for t in _applicable_templates(user):
        SignedAgreement.objects.create(
            user=user,
            template=t,
            credential=t.credential,
            signer_name=user.full_name,
            content_hash=t.content_hash,
            state="approved",
            expires_on=timezone.now().date() + dt.timedelta(days=365),
            approved_at=timezone.now(),
        )


@pytest.mark.parametrize("role", list(PAGES))
def test_a_stack_spaces_its_children_by_its_gap_alone(live_server, engine, role):
    if role == "member":
        sign_every_agreement(ACCOUNTS[role])
    reach = pages_for(role)
    urls = {pat: [u for u in reach if re.fullmatch(pat, u)] for pat in PAGES[role]}
    assert all(urls.values()), f"no page matches {[p for p, us in urls.items() if not us]}"
    uneven, cramped = [], []
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        sign_in(page, live_server.url, ACCOUNTS[role], raise_level=role == "sysadmin")
        for url in [us[0] for us in urls.values()]:
            page.goto(f"{live_server.url}{url}")
            pairs = page.evaluate(EXTRA)
            assert pairs, f"{url} has a stack of two or more"
            uneven += [(url, p) for p in pairs if abs(p["extra"]) > 1]
            cramped += [(url, f) for f in page.evaluate(CRAMPED)]
        browser.close()

    assert not uneven, f"space between a stack's children beyond its gap: {uneven}"
    assert not cramped, f"a field closer than --space-4 to the field above it: {cramped}"
