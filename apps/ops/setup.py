"""A club's first run (A55): what still holds the shipped example values, and whether a sysadmin
has said the club is set up. Until then the settings page leads with the checklist, and the
club's mail cannot be switched on."""

from __future__ import annotations

from django.conf import settings as dj
from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils import timezone

from .config import _read, flatten, set_setting, setting

SET_UP_KEY = "club.set_up_on"  # the date the club was marked set up; state, not in club.yaml

# Values a club replaces: a callsign of N0CALL or an address at example.org is not the club's.
IDENTITY = [
    "club.name",
    "club.short_name",
    "club.callsign",
    "club.public_page",
    "club.contact_email",
]
MAIL = ["club.sending_address", "club.sending_display_name"]
# Every page or message needs these; emptied, the club reads "the club" and its mail goes out
# from an example address (A66).
REQUIRED = {"club.name", "club.short_name", "club.sending_address"}
BRANDING = [
    "branding.logo",
    "branding.favicon",
    "branding.apple_touch_icon",
    "branding.maskable_icon",
]
# Often kept as shipped, so they are named for review rather than as unfinished.
LISTS = [
    "member_categories",
    "club_positions",
    "slot_roles",
    "non_operating_slot_kinds",
    "credential_types",
]


def is_set_up() -> bool:
    return bool(setting(SET_UP_KEY))


def mark_set_up(actor) -> None:
    set_setting(actor, SET_UP_KEY, timezone.now().date().isoformat())


def _shipped() -> dict:
    return flatten(_read(dj.CLUB_DEFAULTS_DIR) or {})


def checklist() -> list[dict]:
    """One line per part of the club: its name, where it is set, and what in it is still the
    shipped example (empty when nothing is)."""
    from apps.credentials.models import AgreementTemplate

    from .models import AuditLog
    from .views_settings import SETTING_WORDS

    shipped = _shipped()

    def still(keys):
        return [
            SETTING_WORDS.get(k, (k, ""))[0]
            for k in keys
            if (k in shipped and shipped[k] is not None and setting(k) == shipped[k])
            or (k in REQUIRED and not setting(k))
        ]

    settings_url = reverse("settings_page")
    levels_edited = AuditLog.objects.filter(action="group.capabilities_changed").exists()
    examples = list(
        AgreementTemplate.objects.filter(is_current=True, key__endswith=".example").values_list(
            "title", flat=True
        )
    )
    privacy = setting("privacy_notice_html") == shipped.get("privacy_notice_html")
    return [
        {
            "part": "Club identity",
            "url": settings_url + "#g-club-identity",
            "still": still(IDENTITY),
        },
        {"part": "Branding", "url": settings_url + "#g-branding", "still": still(BRANDING)},
        {
            "part": "The club's own lists",
            "url": settings_url + "#g-the-clubs-own-lists",
            "still": still(LISTS),
            "review": True,
        },
        {
            "part": "Who may do what",
            "url": reverse("groups_page"),
            "still": [] if levels_edited or not Group.objects.exists() else ["The shipped levels"],
            "review": True,
        },
        {"part": "Agreements", "url": reverse("agreements_manage"), "still": examples},
        {
            "part": "Privacy notice",
            "url": settings_url + "#pn",
            "still": ["The shipped notice"] if privacy else [],
        },
        {"part": "Mail", "url": settings_url + "#g-mail", "still": still(MAIL)},
    ]
