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
