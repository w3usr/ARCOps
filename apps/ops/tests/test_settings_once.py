"""The club's settings are read once a request, all in one query.

A page asked for each setting on its own, and list pages asked again for every row: about twenty
queries a page went to settings alone, each a network round trip on a database server.
"""

import io

import pytest
from django.core.management import call_command
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext

from apps.accounts.models import User
from apps.ops.config import read_once, set_setting, setting

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def club():
    call_command("club_import", stdout=io.StringIO())


def _settings_reads(q):
    return [x["sql"] for x in q.captured_queries if "ops_clubsetting" in x["sql"]]


def test_within_a_call_every_setting_comes_from_one_query():
    @read_once
    def page():
        return [setting(k) for k in ("club.name", "club.short_name", "member_categories")] + [
            setting("no.such.setting", "its default")
        ]

    with CaptureQueriesContext(connection) as q:
        name, short, categories, missing = page()
    assert name and short and categories and missing == "its default"
    assert len(_settings_reads(q)) == 1, _settings_reads(q)


def test_a_setting_saved_in_a_request_reads_as_saved_later_in_it():
    @read_once
    def save_then_render():
        setting("club.short_name")
        set_setting(None, "club.short_name", "New ARC")
        return setting("club.short_name")

    assert save_then_render() == "New ARC"


def test_a_page_reads_the_club_settings_once():
    off = User.objects.create_user("off@example.org", "pw-Testing-123", groups=["officer"])
    for n in range(5):
        User.objects.create_user(f"m{n}@example.org", "pw-Testing-123", groups=["member"])
    c = Client()
    c.force_login(off)
    c.get("/members/")  # warm caches (content types)
    with CaptureQueriesContext(connection) as q:
        assert c.get("/members/").status_code == 200
    assert len(_settings_reads(q)) == 1, _settings_reads(q)


def test_the_settings_page_does_not_ask_once_per_setting():
    """Whether each setting was edited here was one query a setting, about fifty a page."""
    sa = User.objects.create_user("sa@example.org", "pw-Testing-123", is_superuser=True)
    c = Client()
    c.force_login(sa)
    s = c.session
    s["acting_view"] = "sysadmin"
    s.save()
    c.get("/ops/settings/")
    with CaptureQueriesContext(connection) as q:
        assert c.get("/ops/settings/").status_code == 200
    assert len(_settings_reads(q)) <= 4, len(_settings_reads(q))


def test_a_setting_stored_as_null_stays_null_in_and_out_of_a_request():
    """A club's file may say "nothing" on purpose: an empty list of credentials needing an
    institution address asks for none. Read as the caller's default, it asked for both."""
    key, default = "credentials_needing_institution_email", ["station_access", "it_access"]
    set_setting(None, key, None)
    assert setting(key, default) is None
    assert read_once(lambda: setting(key, default))() is None


def test_mail_still_has_a_sender_with_the_sending_address_stored_as_null():
    """An empty sending address broke every message; the page now refuses to empty it (A66),
    and a value imported empty still leaves the From line whole."""
    from apps.comms.services import sender

    set_setting(None, "club.sending_address", None)
    set_setting(None, "club.sending_display_name", None)
    assert sender() == "Club Operations <ops@example.org>"


def test_emptying_an_optional_text_box_stores_it_empty_not_null():
    """Stored as null, an emptied box read as the template's None; stored empty, it reads empty
    and a deliberate null elsewhere keeps its meaning."""
    set_setting(None, "club.university", "Example University")
    u = User.objects.create_user(
        "sa@example.org", "pw-Testing-123", is_superuser=True, first_name="A", last_name="B"
    )
    c = Client()
    c.force_login(u)
    s = c.session
    s["acting_view"] = "sysadmin"
    s.save()
    assert c.post("/ops/settings/", {"club.university": "  "}).status_code == 302
    assert setting("club.university", "x") == ""
    assert c.post("/ops/settings/", {"club.department": ""}).status_code == 302
    assert setting("club.department", "x") is None, "an unset box left empty stays unset"


def test_the_manifest_still_loads_with_the_short_name_cleared():
    set_setting(None, "club.short_name", None)
    assert Client().get("/manifest.webmanifest").status_code == 200
