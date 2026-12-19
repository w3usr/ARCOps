"""What a captain or guardian types into the event's rule, limit, contest and responsible-adult
forms: a value the form never offers is refused or dropped, never saved and never an error page."""

from datetime import timedelta

import pytest
from django.test import Client
from django.utils import timezone

from apps.accounts.models import Guardianship
from apps.events.models import EligibilityRule, OperatingLimit, ResponsibleAdult, SignUp
from apps.ops.models import ClubSetting

from .test_phase2 import _event, _user

pytestmark = pytest.mark.django_db


def _client(user):
    c = Client()
    c.force_login(user)
    return c


@pytest.fixture
def ward():
    """A guardian's client and their ward's sign-up."""
    parent = _user("parent@example.org", first_name="Pat", last_name="Parent")
    kid = _user("kid@example.org", first_name="Kit", last_name="Parent", under_18=True)
    Guardianship.objects.create(minor=kid, guardian=parent)
    _, slots = _event(timezone.now() + timedelta(days=2))
    su = SignUp.objects.create(slot=slots[0], user=kid, role="observer")
    return _client(parent), su


@pytest.mark.parametrize(
    "data",
    [
        {"action": "remove", "adult": "abc"},
        {"action": "member", "member": "abc"},
        {"action": "member", "member": "\u00b2"},
        {"action": "member", "member": "99999999999999999999999"},
        {"action": "pick", "saved": "Al Adult|al@example.org|555-0100|abc"},
    ],
)
def test_a_non_number_id_is_not_found_rather_than_an_error_page(ward, data):
    c, su = ward
    r = c.post(f"/events/signup/{su.pk}/adults/", data)
    assert r.status_code in (302, 404)
    assert not ResponsibleAdult.objects.filter(signup=su, member__isnull=False).exists()


def test_an_adult_picked_from_the_saved_list_needs_a_phone(ward):
    c, su = ward
    c.post(f"/events/signup/{su.pk}/adults/", {"action": "pick", "saved": "Al Adult|||"})
    assert not ResponsibleAdult.objects.filter(signup=su).exists()


def test_an_adult_picked_from_the_saved_list_is_cut_to_the_field_lengths(ward):
    c, su = ward
    saved = f"{'A' * 300}|{'e' * 300}@example.org|{'5' * 60}|"
    c.post(f"/events/signup/{su.pk}/adults/", {"action": "pick", "saved": saved})
    a = ResponsibleAdult.objects.get(signup=su)
    assert (len(a.name), len(a.email), len(a.phone)) == (120, 254, 30)


@pytest.fixture
def captained(officer):
    ev, slots = _event(timezone.now() + timedelta(days=2), captain=officer)
    return ev, slots, _client(officer)


def test_a_license_class_off_the_ladder_is_not_kept(captained):
    ev, _, c = captained
    c.post(f"/events/{ev.pk}/eligibility/", {"class_operator": "Bogus", "minors_operator": "on"})
    assert not EligibilityRule.objects.filter(min_license_class="Bogus").exists()


def test_a_license_class_on_the_ladder_is_kept(captained):
    ev, _, c = captained
    c.post(f"/events/{ev.pk}/eligibility/", {"class_operator": "Extra"})
    assert EligibilityRule.objects.get(event=ev, role="operator").min_license_class == "Extra"


def test_only_the_clubs_categories_are_kept(captained):
    ev, _, c = captained
    c.post(
        f"/events/{ev.pk}/eligibility/",
        {"class_operator": "Extra", "cat_operator": ["student", "bogus"]},
    )
    assert EligibilityRule.objects.get(event=ev, role="operator").categories == ["student"]


@pytest.mark.parametrize("field", ["max_hours_per_day", "max_total_hours"])
def test_negative_hours_are_refused(captained, field):
    ev, _, c = captained
    r = c.post(f"/events/{ev.pk}/limits/", {field: "-6", "day_basis": "utc"}, follow=True)
    assert not OperatingLimit.objects.filter(event=ev).exists()
    said = {"max_hours_per_day": "per day", "max_total_hours": "for the event"}[field]
    assert f"{said}: cannot be below 0 hours" in r.content.decode(), "the message names its box"


def test_the_calendar_reference_can_be_cleared(captained):
    ev, _, c = captained
    c.post(f"/events/{ev.pk}/contest/", {"calendar_ref": "123"})
    c.post(f"/events/{ev.pk}/contest/", {"calendar_ref": ""})
    ev.refresh_from_db()
    assert ev.calendar_ref is None


@pytest.mark.parametrize("typed", ["2147483648", "99999999999999999999999", "12a"])
def test_a_calendar_reference_out_of_range_is_refused(captained, typed):
    ev, _, c = captained
    c.post(f"/events/{ev.pk}/contest/", {"calendar_ref": "123"})
    r = c.post(f"/events/{ev.pk}/contest/", {"calendar_ref": typed})
    assert r.status_code == 200  # the step again, not an error page
    assert "Must be the number from the calendar page&#x27;s address." in r.content.decode()
    ev.refresh_from_db()
    assert ev.calendar_ref == 123


def test_a_slot_override_for_a_role_the_club_has_not_got_is_refused(captained):
    ev, slots, c = captained
    c.post(
        f"/events/{ev.pk}/slot/{slots[0].pk}/eligibility/",
        {"role": "bogus", "drawn_for": "bogus", "class": "Extra"},
    )
    assert not EligibilityRule.objects.filter(slot=slots[0]).exists()


def test_the_opening_added_message_names_the_role_and_categories_in_words(captained):
    ev, _, c = captained
    ClubSetting.objects.filter(key="slot_roles").update(
        value=[{"key": "control_op", "label": "Control operator", "on_air": True}]
    )
    opens = (timezone.now() + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M")
    r = c.post(
        f"/events/{ev.pk}/openings/add/",
        {"role": "control_op", "opens_at": opens, "categories": ["community"]},
        follow=True,
    )
    body = r.content.decode()
    assert "Control operator opens" in body and "to Community Member" in body
