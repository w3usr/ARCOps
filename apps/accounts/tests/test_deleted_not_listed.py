"""A deleted account keeps its row, and keeps out of the lists of people.

The row of a deleted account survives on purpose, so a past roster still adds up, but the directory
is who the club has now.
"""

from datetime import UTC, datetime, timedelta

import pytest
from django.core.management import call_command
from django.test import Client
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.services import archive_member, delete_account
from apps.events.models import Event, Location, Position, SignUp
from apps.events.services.slots import generate_slots

pytestmark = pytest.mark.django_db
PASSWORD = "a-Long-Password-77!"


@pytest.fixture(autouse=True)
def club():
    call_command("club_import")


def _sysadmin():
    return User.objects.create_user(
        "sys@example.org", PASSWORD, first_name="Sys", last_name="Admin", is_superuser=True
    )


def _as(user, view="sysadmin"):
    c = Client()
    c.force_login(user)
    if user.is_superuser:
        s = c.session
        s["acting_view"] = view
        s.save()
    return c


def test_a_deleted_account_leaves_the_directory():
    sysadmin = _sysadmin()
    gone = User.objects.create_user(
        "gone@example.org", PASSWORD, groups=["member"], first_name="Kay", last_name="Craigie"
    )
    c = _as(sysadmin)
    assert "Craigie" in c.get("/members/").content.decode()

    delete_account(sysadmin, gone, "testing")

    body = c.get("/members/").content.decode()
    assert "Deleted member" not in body, "the directory is who the club has now"
    assert "Craigie" not in body  # a surname, not a first name: "Ann" hides inside "Announcements"
    gone.refresh_from_db()
    assert gone.deleted_at is not None, "the row stays; only the listing changes"


def test_an_archived_account_is_out_of_the_directory_too():
    """The rule that was already right, kept honest beside the new one."""
    sysadmin = _sysadmin()
    left = User.objects.create_user(
        "left@example.org", PASSWORD, groups=["member"], first_name="Ann", last_name="Former"
    )
    from apps.accounts.services import request_closure

    request_closure(left)  # closed or suspended before archived
    archive_member(sysadmin, User.objects.get(pk=left.pk), "graduated")
    assert "Former" not in _as(sysadmin).get("/members/").content.decode()
    assert "Former" in _as(sysadmin).get("/members/?archived=yes").content.decode()


def test_a_deleted_member_still_holds_their_place_on_a_past_roster():
    """Why the row is kept at all: the counts must not change under the club's feet."""
    sysadmin = _sysadmin()
    gone = User.objects.create_user(
        "gone2@example.org", PASSWORD, groups=["member"], first_name="Kay", last_name="Craigie"
    )
    event = Event.objects.create(
        title="Past contest", state=Event.State.COMPLETED, created_by=sysadmin
    )
    start = datetime(2026, 1, 3, 0, 0, tzinfo=UTC)
    event.start, event.end = start, start + timedelta(hours=2)
    event.save(update_fields=["start", "end"])
    loc = Location.objects.create(event=event, name="Club station")
    pos = Position.objects.create(location=loc, name="Run", order=1)
    slot = generate_slots(event, [pos], minutes=60)[0]
    SignUp.objects.create(slot=slot, user=gone, role="operator")

    delete_account(sysadmin, gone, "testing")

    assert SignUp.objects.filter(slot=slot).count() == 1, "the past sign-up survives"
    gone.refresh_from_db()
    assert gone.full_name == "Deleted member"


def test_deletion_clears_the_notification_switch_and_keeps_the_last_sign_in():
    """What the retained row may and may not hold.

    The subscriptions go with the account, so the switch that governed them is a leftover
    preference. `last_login` stays on purpose, for audit and investigation.
    """
    sysadmin = _sysadmin()
    gone = User.objects.create_user(
        "push@example.org", PASSWORD, groups=["member"], first_name="Kay", last_name="Craigie"
    )
    gone.push_enabled = True
    gone.last_login = timezone.now()
    gone.save(update_fields=["push_enabled", "last_login"])

    delete_account(sysadmin, gone, "testing")

    gone.refresh_from_db()
    assert gone.push_enabled is False, "a dead switch on an account that cannot sign in"
    assert gone.last_login is not None, "kept deliberately; do not tidy this away"


def test_a_deleted_account_cannot_be_named_as_a_responsible_adult():
    sysadmin = _sysadmin()
    gone = User.objects.create_user(
        "adult@example.org", PASSWORD, groups=["member"], first_name="Kay", last_name="Craigie"
    )
    delete_account(sysadmin, gone, "testing")
    assert gone not in User.objects.with_access().filter(under_18=False)


def test_deletion_takes_the_address_joined_with_too():
    sysadmin = _sysadmin()
    gone = User.objects.create_user(
        "kid@example.edu", PASSWORD, groups=["member"], first_name="Kid", last_name="Gone"
    )
    gone.joined_with, gone.verification_deadline = "kid@example.edu", timezone.now()
    gone.save(update_fields=["joined_with", "verification_deadline"])
    delete_account(sysadmin, gone, "testing")
    gone.refresh_from_db()
    assert gone.joined_with == "" and gone.verification_deadline is None
