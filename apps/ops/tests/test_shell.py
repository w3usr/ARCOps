"""The application shell and the sign-in page."""

import re
from pathlib import Path

import pytest
from django.contrib.auth.models import Group
from django.test import Client
from django.urls import reverse

from apps.accounts.models import User
from apps.ops import config
from apps.ops.models import ClubSetting

pytestmark = pytest.mark.django_db


def _set(key, value):
    ClubSetting.objects.update_or_create(key=key, defaults={"value": value})


def test_sign_in_page_is_the_centered_card_without_signup_or_contact_noise(client: Client):
    body = client.get("/accounts/login/").content.decode()
    assert 'class="auth"' in body and "auth-head" in body and "auth-hero" not in body
    assert "invitation from a club officer" not in body
    assert "Times are shown" not in body
    assert "mailto:" not in body  # the footer names the club and links its page, nothing else
    assert "Forgot your password?" in body
    # No inline executable script: the CSP allows own-origin files only.
    assert not [
        t
        for t in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", body)
        if 'type="application/json"' not in t
    ]


def test_signing_out_says_so_inside_the_card_not_in_a_band_above_it():
    u = User.objects.create_user("m@example.org", "pw-Testing-123", first_name="Mo", last_name="M")
    u.groups.set(Group.objects.filter(name="member"))
    c = Client()
    c.force_login(u)
    body = c.post("/accounts/logout/", follow=True).content.decode()
    card = body[body.index('class="auth-card"') :]
    assert body.count('class="messages"') == 1
    assert "You have signed out." in card


def test_footer_links_the_club_page_and_credits_the_product(client: Client):
    _set("club.public_page", "https://example.edu/radio")
    _set("club.callsign", "N0CLB")
    _set("club.name", "Example Radio Club")
    body = client.get("/accounts/login/").content.decode()
    assert '<a href="https://example.edu/radio">N0CLB Example Radio Club</a>' in body
    assert "Powered by" in body
    assert '<a href="/acknowledgments/">NASA award 80NSSC25K7026</a>' in body
    assert '<p class="credit"><a href="/help/">Help</a> · ' in body


def test_help_opens_signed_out_in_the_clubs_own_words(client: Client):
    """A51: the help names the club as configured, and an invitation's holder can read it."""
    _set("club.short_name", "EXRC")
    _set("club.contact_email", "club@example.org")
    body = client.get("/help/").content.decode()
    assert "<h1>Help</h1>" in body
    assert "at EXRC" in body
    assert 'href="mailto:club@example.org"' in body
    # Every topic the index lists opens: a route whose template is missing fails here.
    topics = re.findall(r'href="(/help/[^"]+/)"', body)
    assert topics and all(client.get(t).status_code == 200 for t in topics)


HELP_PAGES = sorted(
    p.stem
    for p in (Path(__file__).resolve().parents[3] / "templates" / "help").glob("*.html")
    if p.stem != "index" and not p.stem.startswith("_")
)


@pytest.mark.parametrize("page", HELP_PAGES)
def test_every_help_page_has_its_route_opens_signed_out_and_is_on_the_index(client, page):
    """A51: rendering each page resolves every link on it, so a renamed or removed page it links
    fails here rather than in front of a member; a page without a route fails too."""
    url = reverse(f"help_{page}")
    assert client.get(url).status_code == 200
    assert f'href="{url}"' in client.get("/help/").content.decode()


def test_acknowledgments_carry_the_award_sentence_and_disclaimer(client: Client):
    """A47: signed out too, since the footer that links here is on every page."""
    body = client.get("/acknowledgments/").content.decode()
    assert "supported by NASA under award No. 80NSSC25K7026." in body
    assert "do not necessarily reflect the views of the National Aeronautics" in body


def test_signed_in_pages_get_the_sidebar_with_the_current_page_marked():
    u = User.objects.create_user("m@example.org", "pw-Testing-123", first_name="Mo", last_name="M")
    u.groups.set(Group.objects.filter(name="member"))
    u.save()
    c = Client()
    c.force_login(u)
    body = c.get("/events/").content.decode()
    assert 'id="sidenav"' in body
    assert re.search(r'href="/events/"\s+aria-current="page"', body)
    assert ">Invite<" not in body  # officers only


def test_accent_comes_from_club_config_when_it_carries_white_text(client: Client):
    _set("branding.accent", "#401068")
    assert "--brand: #401068" in client.get("/accounts/login/").content.decode()


def test_accent_that_fails_aa_contrast_falls_back_to_the_default():
    _set("branding.accent", "#ffff00")
    assert config.accent_color() == config.DEFAULT_ACCENT
    _set("branding.accent", "not-a-color")
    assert config.accent_color() == config.DEFAULT_ACCENT
    _set("branding.accent", "#401068")
    assert config.accent_color() == "#401068"
    assert config.contrast("#ffffff", "#401068") > 4.5


def test_an_accent_that_carries_white_but_not_its_own_tint_falls_back(caplog):
    """#767676 is 4.54:1 under white text, but the active menu entry sets it as text on its
    own 9% tint, which is lighter than white is dark: about 4.1:1."""
    assert config.contrast("#ffffff", "#767676") > 4.5
    _set("branding.accent", "#767676")
    assert config.accent_color() == config.DEFAULT_ACCENT
    assert "the club color on its container" in caplog.text
    assert all(r >= 4.5 for r in config.role_contrasts("#401068").values())


def test_the_server_measures_the_mixes_the_stylesheet_draws():
    """tokens.css's color-mix() roles and ROLE_MIXES are one list, so what is checked is what is drawn."""
    from pathlib import Path

    css = (Path(config.__file__).resolve().parents[2] / "static" / "css" / "tokens.css").read_text()
    drawn = {
        (int(pct) / 100, other)
        for pct, other in re.findall(
            r"color-mix\(in oklab, var\(--brand\) (\d+)%, (#[0-9a-f]{6})\)", css
        )
    }
    assert drawn == set(config.ROLE_MIXES.values())
    assert f"--bg: {config.DARK_BG}" in css and f"--accent-fg: {config.DARK_ON_ACCENT}" in css
    assert f"--canvas: {config.CANVAS}" in css and f"--canvas: {config.DARK_CANVAS}" in css


def test_home_lists_the_soonest_events_whatever_order_they_were_created_in():
    """Home read the first ten events by creation order and sorted those, so with more than ten
    coming up the soonest, if it was created last, was missing."""
    from datetime import timedelta

    from django.utils import timezone

    from apps.events.models import Event

    now = timezone.now()
    for i in range(11, 0, -1):  # the soonest is created last
        start = now + timedelta(days=i)
        Event.objects.create(
            title=f"Net number {i:02d}",
            state=Event.State.PUBLISHED,
            start=start,
            end=start + timedelta(hours=2),
        )
    u = User.objects.create_user("m@example.org", "pw-Testing-123", first_name="Mo", last_name="M")
    u.groups.set(Group.objects.filter(name="member"))
    c = Client()
    c.force_login(u)
    body = c.get("/").content.decode()
    assert "Net number 01" in body and "Net number 10" in body
    assert "Net number 11" not in body
