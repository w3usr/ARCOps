"""A55: the first-run checklist on the settings page, and mail kept off until the club is set up."""

import io
import json

import pytest
from django.core.management import call_command
from django.test import Client

from apps.accounts.models import User
from apps.ops.config import set_setting, setting
from apps.ops.setup import checklist, is_set_up

pytestmark = pytest.mark.django_db


@pytest.fixture
def sysadmin():
    call_command("club_import", stdout=io.StringIO())  # the shipped example values
    u = User.objects.create_user(
        "sa@example.org", "pw-Testing-123", is_superuser=True, first_name="A", last_name="B"
    )
    c = Client()
    c.force_login(u)
    s = c.session
    s["acting_view"] = "sysadmin"
    s.save()
    return c


def _line(part):
    return next(line for line in checklist() if line["part"] == part)


def test_the_checklist_names_what_is_still_the_example_until_marked(sysadmin):
    c = sysadmin
    page = c.get("/ops/settings/").content.decode()
    assert "Setting up the club" in page and "Mark the club as set up" in page
    assert "Club callsign" in _line("Club identity")["still"]
    assert len(_line("Agreements")["still"]) == 2  # both shipped agreements are examples
    assert _line("Privacy notice")["still"] and _line("Mail")["still"]

    set_setting(None, "club.callsign", "W1AW")
    assert "Club callsign" not in _line("Club identity")["still"]
    set_setting(None, "club.sending_address", None)  # imported empty: not done either (A66)
    assert "Mail comes from" in _line("Mail")["still"]

    # Mail cannot be switched on before the club is marked set up; nothing else saves either.
    r = c.post("/ops/settings/", {"defaults.email_delivery": "on", "club.short_name": "Mine"})
    assert r.status_code == 200 and "once the club is marked set up" in r.content.decode()
    assert setting("defaults.email_delivery") == "off" and setting("club.short_name") != "Mine"

    r = c.post("/ops/settings/", {"action": "set_up"})
    assert r.status_code == 302 and is_set_up()
    assert "Setting up the club" not in c.get("/ops/settings/").content.decode()
    r = c.post("/ops/settings/", {"defaults.email_delivery": "on"})
    assert r.status_code == 302 and setting("defaults.email_delivery") == "on"


def test_a_club_that_changed_its_lists_has_them_done(sysadmin):
    from apps.ops.views_settings import SETTING_WORDS

    MEMBER_CATEGORIES = SETTING_WORDS["member_categories"][0]
    assert MEMBER_CATEGORIES in _line("The club's own lists")["still"]
    rows = setting("member_categories") + [{"key": "alumni", "label": "Alumni"}]
    set_setting(None, "member_categories", json.loads(json.dumps(rows)))
    assert MEMBER_CATEGORIES not in _line("The club's own lists")["still"]


def test_an_installation_already_sending_mail_is_marked_set_up_by_the_migration():
    from importlib import import_module

    from django.apps import apps

    from apps.ops.models import ClubSetting

    migration = import_module("apps.ops.migrations.0014_existing_clubs_are_set_up")
    ClubSetting.objects.create(key="defaults.email_delivery", value="off")
    migration.mark(apps, None)
    assert not is_set_up()
    ClubSetting.objects.filter(key="defaults.email_delivery").update(value="on")
    migration.mark(apps, None)
    assert is_set_up()
