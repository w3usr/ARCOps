"""A credential is held on the slot's day where the event is, not in UTC; a seat held by an open
waitlist offer is held on every page as at sign-up; a split or merge sends reminders again; a
duplicated slot is not closed."""

import datetime as dt
from zoneinfo import ZoneInfo

import pytest
from django.utils import timezone

from apps.accounts.models import User
from apps.credentials.models import CredentialType, SignedAgreement
from apps.events.models import (
    EligibilityRule,
    Event,
    Location,
    Position,
    RoleCapacity,
    SignUp,
    Slot,
    Waitlist,
)
from apps.events.services import reshape, roster
from apps.events.services.eligibility import can_sign_up
from apps.events.services.manage import duplicate_event
from apps.events.services.mentors import mentor_needs
from apps.events.services.viability import evaluate
from apps.events.services.waitlist import seats_open
from apps.ops.models import ClubSetting

pytestmark = pytest.mark.django_db

NEW_YORK = ZoneInfo("America/New_York")
YEAR = timezone.now().year + 1


@pytest.fixture(autouse=True)
def club():
    ClubSetting.objects.create(
        key="slot_roles",
        value=[
            {"key": "operator", "on_air": True},
            {"key": "mentor", "on_air": True, "requires_license": True},
        ],
    )
    ClubSetting.objects.create(
        key="viability_rule_default.require_all_of", value=[{"credential": "station_access"}]
    )
    CredentialType.objects.get_or_create(
        key="station_access", defaults={"label": "Station access", "established_by": "agreement"}
    )


def person(name):
    return User.objects.create_user(
        f"{name}@example.org", "x", first_name=name.title(), last_name="T", groups=["member"]
    )


def a_slot(start, hours=1, seats=1, role="operator"):
    ev = Event.objects.create(title="Night", state="published", display_timezone="America/New_York")
    ev.start, ev.end = start, start + dt.timedelta(hours=hours)
    ev.save(update_fields=["start", "end"])
    pos = Position.objects.create(
        location=Location.objects.create(event=ev, name="Shack"), name="Run"
    )
    slot = Slot.objects.create(position=pos, start=ev.start, end=ev.end)
    RoleCapacity.objects.create(slot=slot, role=role, capacity=seats)
    return Slot.objects.get(pk=slot.pk)  # as every page reads it: in UTC


# -- the slot's day is the club's day -----------------------------------------------------------


def test_an_agreement_expiring_on_the_slots_local_day_is_held_for_an_evening_slot():
    # 19:00 in New York on Dec 31 is already Jan 1 in UTC.
    slot = a_slot(dt.datetime(YEAR, 12, 31, 19, tzinfo=NEW_YORK))
    ann = person("ann")
    SignedAgreement.objects.create(
        user=ann,
        credential=CredentialType.objects.get(key="station_access"),
        signer_name="Ann",
        state="approved",
        expires_on=dt.date(YEAR, 12, 31),
    )
    EligibilityRule.objects.create(
        event=slot.event, slot=slot, role="operator", required_credentials=["station_access"]
    )
    assert can_sign_up(ann, slot, "operator") == (True, "")
    su = SignUp.objects.create(slot=slot, user=ann, role="operator")
    assert evaluate(slot).reasons == []
    cell, _ = roster.cell_for(slot, ann)
    assert cell.badges[su.pk] == [("S", "station access")]


# -- a seat an offer holds is held on every page --------------------------------------------------


@pytest.mark.parametrize("lapsed", [False, True])
def test_a_seat_held_by_an_offer_is_full_on_every_page_until_the_offer_is_passed_on(lapsed):
    """An offer holds its seat on the roster, the slot page and the mentor page as it does at
    sign-up; and one past its window still holds it until the next in line is offered it."""
    slot = a_slot(timezone.now() + dt.timedelta(days=3), role="mentor")
    bob, carol = person("bob"), person("carol")
    expires = timezone.now() + dt.timedelta(hours=-1 if lapsed else 11)
    Waitlist.objects.create(
        slot=slot, user=bob, role="mentor", state="offered", offer_expires_at=expires
    )
    assert not seats_open(slot, "mentor", carol)
    assert roster.cell_for(slot, carol)[0].open_roles == []
    assert mentor_needs(viewer_is_member=True) == []
    # the person holding the offer sees the seat as theirs (accepting checks the window)
    assert seats_open(slot, "mentor", bob)
    assert roster.cell_for(slot, bob)[0].open_roles == ["mentor"]


# -- a split or merge sends the reminder again -----------------------------------------------------


def test_a_split_slots_people_get_a_reminder_for_each_half():
    """The reminder's links name the slot's hours, which a split changes: both halves are due
    a reminder again, and their confirmation stands, as their hours did not change."""
    start = timezone.now() + dt.timedelta(days=3)
    slot = a_slot(start, hours=2)
    ann, confirmed = person("ann"), timezone.now()
    SignUp.objects.create(
        slot=slot, user=ann, role="operator", confirmed_at=confirmed, reminder_sent_at=confirmed
    )
    second = reshape.split(ann, slot, start + dt.timedelta(hours=1))
    for half in (slot, second):
        su = half.signups.get()
        assert su.reminder_sent_at is None and su.confirmed_at == confirmed


def test_someone_in_both_merged_slots_gets_a_reminder_for_the_longer_one():
    start = timezone.now() + dt.timedelta(days=3)
    first = a_slot(start)
    second = Slot.objects.create(
        position=first.position, start=first.end, end=first.end + dt.timedelta(hours=1)
    )
    RoleCapacity.objects.create(slot=second, role="operator", capacity=1)
    ann, sent = person("ann"), timezone.now()
    for s in (first, second):
        SignUp.objects.create(
            slot=s, user=ann, role="operator", confirmed_at=sent, reminder_sent_at=sent
        )
    reshape.merge(ann, first, second)
    su = first.signups.get()
    assert su.reminder_sent_at is None and su.confirmed_at == sent


# -- a duplicated event's slots are open -----------------------------------------------------------


def test_next_years_copy_of_a_closed_slot_is_open():
    slot = a_slot(timezone.now() + dt.timedelta(days=3))
    Slot.objects.filter(pk=slot.pk).update(closed=True)
    copy = duplicate_event(slot.event, person("ann"), shift=dt.timedelta(days=364))
    assert [s.closed for s in Slot.objects.filter(position__location__event=copy)] == [False]
