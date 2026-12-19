"""A no-show only on a checked-in sign-up (FR-124); the coverage overview's weeks (FR-68)."""

import pytest
from django.test import Client
from django.utils import timezone

from apps.events.models import SignUp
from apps.events.tests.test_viability import person, slot_for

pytestmark = pytest.mark.django_db


def test_a_sign_up_nobody_checked_in_cannot_be_marked_a_no_show(officer):
    """A no-show takes away the credit a check-in gave; without a check-in there is none, and the
    mark would lock a future sign-up in the record so its member could no longer give it up."""
    su = SignUp.objects.create(slot=slot_for(), user=person("pat"), role="operator")
    c = Client()
    c.force_login(officer)
    r = c.post(f"/events/signup/{su.pk}/no-show/", follow=True)
    su.refresh_from_db()
    assert not su.no_show and su.kept == ""
    assert "Only a checked-in sign-up can be marked a no-show." in r.content.decode()


def test_a_checked_in_sign_up_is_marked_and_unmarked(officer):
    su = SignUp.objects.create(
        slot=slot_for(), user=person("pat"), role="operator", checked_in_at=timezone.now()
    )
    c = Client()
    c.force_login(officer)
    c.post(f"/events/signup/{su.pk}/no-show/")
    su.refresh_from_db()
    assert su.no_show
    c.post(f"/events/signup/{su.pk}/no-show/")
    su.refresh_from_db()
    assert not su.no_show


@pytest.mark.parametrize("weeks", ["abc", "0", "-3", "100000", "4.5", "²", "9" * 5000])
def test_the_overview_falls_back_to_the_club_default_for_weeks_it_cannot_use(officer, weeks):
    c = Client()
    c.force_login(officer)
    r = c.get(f"/events/health/?weeks={weeks}")
    assert r.status_code == 200 and r.context["weeks"] == 6


def test_the_overview_takes_a_sensible_number_of_weeks(officer):
    c = Client()
    c.force_login(officer)
    assert c.get("/events/health/?weeks=12").context["weeks"] == 12
