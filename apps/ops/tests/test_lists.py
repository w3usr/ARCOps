"""FR-89, requirements addendum A56: the club's own lists, each on a page of its own."""

import io

import pytest
from django.core.management import call_command
from django.test import Client

from apps.accounts.models import User
from apps.ops.config import setting
from apps.ops.models import AuditLog

pytestmark = pytest.mark.django_db


@pytest.fixture
def sysadmin():
    call_command("club_import", stdout=io.StringIO())
    u = User.objects.create_user(
        "sa@example.org", "pw-Testing-123", is_superuser=True, first_name="A", last_name="B"
    )
    c = Client()
    c.force_login(u)
    s = c.session
    s["acting_view"] = "sysadmin"
    s.save()
    return c


def _labels():
    return {c["key"]: c["label"] for c in setting("member_categories")}


def test_a_category_is_added_with_a_key_made_once_from_its_name(sysadmin):
    r = sysadmin.post("/ops/lists/categories/new/", {"label": "Alumni & Friends"}, follow=True)
    assert "Alumni &amp; Friends added." in r.content.decode()
    assert _labels()["alumni_friends"] == "Alumni & Friends"
    assert AuditLog.objects.filter(action="setting.changed").exists()
    # Renamed: the key stays, so whoever is in it stays in it.
    User.objects.create_user("al@example.org", "pw-Testing-123", category="alumni_friends")
    sysadmin.post("/ops/lists/categories/alumni_friends/", {"label": "Alumni"})
    assert _labels()["alumni_friends"] == "Alumni"
    # A second "Alumni & Friends" would be refused by name; a new one gets a key of its own.
    sysadmin.post("/ops/lists/categories/new/", {"label": "Alumni friends"})
    assert "alumni_friends_2" in _labels()


def test_a_name_already_taken_is_refused(sysadmin):
    r = sysadmin.post("/ops/lists/categories/new/", {"label": "student"})
    assert "There is already one called student." in r.content.decode()
    assert len(_labels()) == 4


def test_a_category_in_use_is_not_removed_and_says_where(sysadmin):
    User.objects.create_user("st@example.org", "pw-Testing-123", category="student")
    page = sysadmin.get("/ops/lists/categories/student/").content.decode()
    assert "In use: 1 member, 2 agreements." in page and 'value="remove"' not in page
    r = sysadmin.post("/ops/lists/categories/student/", {"action": "remove"}, follow=True)
    assert "Not removed: it is in use (1 member, 2 agreements)." in r.content.decode()
    assert "student" in _labels()


def test_an_unused_category_is_removed(sysadmin):
    sysadmin.post("/ops/lists/categories/new/", {"label": "Alumni"})
    assert 'value="remove"' in sysadmin.get("/ops/lists/categories/alumni/").content.decode()
    r = sysadmin.post("/ops/lists/categories/alumni/", {"action": "remove"}, follow=True)
    assert "Alumni removed." in r.content.decode() and "alumni" not in _labels()


def test_settings_shows_the_names_and_the_way_there_not_json(sysadmin):
    page = sysadmin.get("/ops/settings/").content.decode()
    assert "Student, Faculty, Staff, Community Member" in page
    assert (
        'href="/ops/lists/categories/"' in page
        and 'Edit<span class="sr-only"> the member categories' in page
    )
    assert 'name="member_categories"' not in page


def test_only_who_edits_settings_sees_the_pages():
    call_command("club_import", stdout=io.StringIO())
    c = Client()
    c.force_login(
        User.objects.create_user(
            "m@example.org", "pw-Testing-123", groups=["member"], first_name="M", last_name="M"
        )
    )
    assert c.get("/ops/lists/categories/").status_code == 404
    assert c.post("/ops/lists/categories/new/", {"label": "X"}).status_code == 404


def test_a_position_held_is_not_removed_and_the_last_one_can_be(sysadmin):
    from apps.accounts.models import User

    holder = User.objects.create_user(
        "p@example.org", "pw-Testing-123", club_positions=["president"]
    )
    page = sysadmin.get("/ops/lists/positions/").content.decode()
    assert "1 member holds it" in page
    r = sysadmin.post("/ops/lists/positions/president/", {"action": "remove"}, follow=True)
    assert "Not removed: it is in use (1 member holds it)." in r.content.decode()
    sysadmin.post("/ops/lists/positions/president/", {"label": "Club President"})
    assert {p["key"]: p["label"] for p in setting("club_positions")}[
        "president"
    ] == "Club President"
    # A club may have no positions at all: every unheld one goes, the last included.
    for p in [p for p in setting("club_positions") if p["key"] != "president"]:
        sysadmin.post(f"/ops/lists/positions/{p['key']}/", {"action": "remove"})
    assert [p["key"] for p in setting("club_positions")] == ["president"]
    User.objects.filter(pk=holder.pk).update(club_positions=[])
    sysadmin.post("/ops/lists/positions/president/", {"action": "remove"})
    assert setting("club_positions") == []


def test_a_role_carries_its_two_ticks_and_one_an_event_names_stays(sysadmin):
    from django.utils import timezone

    from apps.events.models import Event, Opening

    ev = Event.objects.create(title="Field Day", state=Event.State.DRAFT)
    Opening.objects.create(event=ev, role="observer", opens_at=timezone.now(), categories=[])
    page = sysadmin.get("/ops/lists/roles/").content.decode()
    assert "On the air, needs a license, not in use" in page  # mentor, as shipped
    assert "1 event" in page  # observer
    r = sysadmin.post("/ops/lists/roles/observer/", {"action": "remove"}, follow=True)
    assert "Not removed: it is in use (1 event)." in r.content.decode()

    sysadmin.post("/ops/lists/roles/new/", {"label": "Logger", "on_air": "on"})
    roles = {r["key"]: r for r in setting("slot_roles")}
    assert roles["logger"] == {
        "key": "logger",
        "label": "Logger",
        "on_air": True,
        "requires_license": False,
    }
    r = sysadmin.post(
        "/ops/lists/roles/logger/", {"label": "Logger", "requires_license": "on"}, follow=True
    )
    assert "Logger saved." in r.content.decode()
    logger = {r["key"]: r for r in setting("slot_roles")}["logger"]
    assert (logger["on_air"], logger["requires_license"]) == (False, True)


def test_a_kind_of_slot_carries_what_it_needs_and_never_takes_operating(sysadmin):
    page = sysadmin.get("/ops/lists/kinds/").content.decode()
    assert "Needs station access, not in use" in page  # setup, as shipped
    assert "Covered by anybody, not in use" in page  # debrief
    sysadmin.post("/ops/lists/kinds/new/", {"label": "Operating", "viability": ["it_access"]})
    kinds = {k["key"]: k for k in setting("non_operating_slot_kinds")}
    assert "operating" not in kinds, "the code's own kind is never made for an item"
    assert kinds["operating_2"]["viability"] == ["it_access"]
    r = sysadmin.post("/ops/lists/kinds/setup/", {"label": "Setup"}, follow=True)
    assert "Setup saved." in r.content.decode()  # its station access unticked
    assert {k["key"]: k for k in setting("non_operating_slot_kinds")}["setup"]["viability"] == []


def test_a_credential_is_established_once_and_the_three_the_code_uses_stay(sysadmin):
    from apps.credentials.models import CredentialType

    page = sysadmin.get("/ops/lists/credentials/").content.decode()
    assert "By the FCC license lookup" in page  # the license, as shipped
    sysadmin.post(
        "/ops/lists/credentials/new/",
        {"label": "Key fob", "established_by": "assertion", "default_expiry": "one_year"},
    )
    assert CredentialType.objects.get(key="key_fob").established_by == "assertion"
    # Once added, how it is held is fixed, and an expiry is an approval's: neither is offered
    # for a credential a sysadmin asserts, and posted ones are ignored.
    page = sysadmin.get("/ops/lists/credentials/key_fob/").content.decode()
    assert 'name="established_by"' not in page and 'name="default_expiry"' not in page
    assert "By a sysadmin&#x27;s say-so" in page
    sysadmin.post(
        "/ops/lists/credentials/key_fob/",
        {
            "label": "Key fob",
            "established_by": "agreement",
            "default_expiry": "next_september_1_skip_august",
        },
    )
    fob = CredentialType.objects.get(key="key_fob")
    assert (fob.established_by, fob.default_expiry) == ("assertion", "one_year")
    r = sysadmin.post("/ops/lists/credentials/key_fob/", {"action": "remove"}, follow=True)
    assert "Key fob removed." in r.content.decode()
    # The code relies on it_access by name, so it stays whatever uses it has.
    page = sysadmin.get("/ops/lists/credentials/it_access/").content.decode()
    assert 'value="remove"' not in page
    r = sysadmin.post("/ops/lists/credentials/it_access/", {"action": "remove"}, follow=True)
    assert "Not removed:" in r.content.decode()
    assert "it_access" in {c["key"] for c in setting("credential_types")}


def test_a_credential_a_rule_asks_for_is_in_use(sysadmin):
    sysadmin.post(
        "/ops/lists/credentials/new/",
        {"label": "Tower climbing", "established_by": "assertion", "default_expiry": "one_year"},
    )
    sysadmin.post("/ops/lists/kinds/setup/", {"label": "Setup", "viability": ["tower_climbing"]})
    page = sysadmin.get("/ops/lists/credentials/tower_climbing/").content.decode()
    assert "In use: 1 rule asks for it." in page
