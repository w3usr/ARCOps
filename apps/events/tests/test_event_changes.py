"""Changing an event once it has a grid: moving its dates, canceling it, and what Manage reports
about it (operating limits across midnight, the Publish summary, coverage)."""

import re
from datetime import UTC, datetime, timedelta

import pytest
from django.test import Client
from django.utils import timezone

from apps.comms.models import Outbox
from apps.events import views_manage
from apps.events.models import (
    Captaincy,
    EligibilityRule,
    Event,
    Location,
    OnAirRange,
    Opening,
    OperatingLimit,
    Position,
    SignUp,
    Slot,
    Waitlist,
)
from apps.events.services.slots import health, limit_report

pytestmark = pytest.mark.django_db


def _event(start, end, state=Event.State.PUBLISHED, title="Field Day Test"):
    e = Event.objects.create(title=title, state=state)
    e.start, e.end = start, end
    e.save(update_fields=["start", "end"])
    pos = Position.objects.create(
        location=Location.objects.create(event=e, name="Club station"), name="Run"
    )
    return e, pos


def test_a_slot_across_midnight_counts_on_each_day_it_covers():
    day1 = datetime(2031, 3, 1, tzinfo=UTC)
    e, pos = _event(day1 + timedelta(hours=18), day1 + timedelta(hours=26))
    OperatingLimit.objects.create(event=e, max_hours_per_day=6, day_basis="utc")
    Slot.objects.create(
        position=pos, start=day1 + timedelta(hours=18), end=day1 + timedelta(hours=22)
    )
    Slot.objects.create(
        position=pos, start=day1 + timedelta(hours=22), end=day1 + timedelta(hours=26)
    )
    report = limit_report(e)
    assert [(d["day"], d["hours"], d["over"]) for d in report["days"]] == [
        ("2031-03-01", 6.0, False),
        ("2031-03-02", 2.0, False),
    ]
    assert report["total"] == 8.0 and not report["over_slot_ids"]


def test_slots_overlapping_across_midnight_count_once():
    day1 = datetime(2031, 3, 1, tzinfo=UTC)
    e, pos = _event(day1 + timedelta(hours=20), day1 + timedelta(hours=28))
    other = Position.objects.create(location=pos.location, name="Second")
    Slot.objects.create(
        position=pos, start=day1 + timedelta(hours=20), end=day1 + timedelta(hours=26)
    )
    Slot.objects.create(
        position=other, start=day1 + timedelta(hours=23), end=day1 + timedelta(hours=28)
    )
    report = limit_report(e)
    assert [(d["day"], d["hours"]) for d in report["days"]] == [
        ("2031-03-01", 4.0),
        ("2031-03-02", 4.0),
    ]
    assert report["total"] == 8.0


def _captain_client(officer, event):
    Captaincy.objects.get_or_create(event=event, user=officer)
    c = Client()
    c.force_login(officer)
    return c


def test_the_publish_summary_keeps_role_names_as_written(officer):
    e, _ = _event(
        datetime(2031, 3, 1, 18, tzinfo=UTC),
        datetime(2031, 3, 1, 22, tzinfo=UTC),
        state=Event.State.DRAFT,
    )
    EligibilityRule.objects.create(event=e, role="operator")
    EligibilityRule.objects.create(event=e, role="mentor")
    body = _captain_client(officer, e).get(f"/events/{e.pk}/manage/publish/").content.decode()
    assert "Who may sign up set for Operator, Mentor" in body


def test_upcoming_coverage_counts_closed_slots_apart(officer):
    start = timezone.now().replace(minute=0, second=0, microsecond=0) + timedelta(days=2)
    e, pos = _event(start, start + timedelta(hours=10))
    for h in range(10):
        Slot.objects.create(
            position=pos,
            start=start + timedelta(hours=h),
            end=start + timedelta(hours=h + 1),
            closed=h < 3,
        )
    report = health(e)
    assert report["counts"]["closed"] == 3 and report["counts"]["empty"] == 7
    body = _captain_client(officer, e).get("/events/health/").content.decode()
    assert '<td data-label="Closed">3</td>' in body


def test_canceling_an_event_withdraws_its_waitlists_and_tells_those_waiting(officer, member):
    start = timezone.now() + timedelta(days=3)
    e, pos = _event(start, start + timedelta(hours=2))
    slot = Slot.objects.create(position=pos, start=start, end=start + timedelta(hours=1))
    entry = Waitlist.objects.create(slot=slot, user=member, role="operator")
    r = _captain_client(officer, e).post(
        f"/events/{e.pk}/cancel/", {"confirm": "yes", "reason": "storm warning"}
    )
    assert r.status_code == 302
    entry.refresh_from_db()
    assert entry.state == Waitlist.State.WITHDRAWN
    told = Outbox.objects.filter(user=member, category="cancellation").get()
    assert "Event canceled" in told.subject and "storm warning" in told.body_html


def test_the_cancel_form_asks_for_the_tick_before_it_posts(officer):
    """The browser holds the form until the box is ticked, so the typed reason is not lost to a
    refusal from the server."""
    start = timezone.now() + timedelta(days=3)
    e, _ = _event(start, start + timedelta(hours=2))
    body = _captain_client(officer, e).get(f"/events/{e.pk}/manage/publish/").content.decode()
    box = re.search(r'<input type="checkbox"[^>]*id="cc"[^>]*>', body)
    assert box and " required" in box.group(0)


def test_back_to_draft_is_offered_only_while_nobody_has_signed_up(officer, member):
    start = timezone.now() + timedelta(days=3)
    e, pos = _event(start, start + timedelta(hours=2))
    slot = Slot.objects.create(position=pos, start=start, end=start + timedelta(hours=1))
    c = _captain_client(officer, e)
    page = f"/events/{e.pk}/manage/publish/"
    # the Status panel's form and the header menu's
    back = f'action="/events/{e.pk}/publish/"'
    assert c.get(page).content.decode().count(back) == 2
    SignUp.objects.create(slot=slot, user=member, role="operator")
    assert back not in c.get(page).content.decode()


def test_help_says_back_to_draft_waits_for_an_event_nobody_has_signed_up_for(officer):
    c = Client()
    c.force_login(officer)
    body = c.get("/help/publishing/").content.decode()
    assert "hides it from members again, while nobody has signed up" in body


def test_a_sign_up_made_after_the_page_checked_is_not_lost_to_regenerating(
    officer, member, monkeypatch
):
    """Regenerate checks for sign-ups again under the slots' lock, so one that landed after the
    first check stops it rather than being deleted with the grid."""
    start = timezone.now().replace(minute=0, second=0, microsecond=0) + timedelta(days=3)
    e, pos = _event(start, start + timedelta(hours=2))
    slot = Slot.objects.create(position=pos, start=start, end=start + timedelta(hours=1))
    su = SignUp.objects.create(slot=slot, user=member, role="operator")
    real, calls = views_manage.has_signups, []

    def checked_before_it_landed(event):
        calls.append(event)
        return False if len(calls) == 1 else real(event)

    monkeypatch.setattr(views_manage, "has_signups", checked_before_it_landed)
    _captain_client(officer, e).post(
        f"/events/{e.pk}/slots/generate/",
        {
            "minutes": "60",
            "setup_slots": "0",
            "breakdown_slots": "0",
            "cap_operator": "1",
            "cap_mentor": "0",
            "confirmed": "yes",
        },
    )
    assert SignUp.objects.filter(pk=su.pk).exists()


def _span(c, e, start, end):
    return c.post(
        f"/events/{e.pk}/span/",
        {"start": f"{start:%Y-%m-%dT%H:%M}", "end": f"{end:%Y-%m-%dT%H:%M}"},
    )


def test_moving_an_event_moves_every_slot_its_on_air_hours_and_openings(
    officer, member, django_capture_on_commit_callbacks
):
    """A year typed wrong and put right: start and end move by the same amount, and so does
    everything on the grid, setup and breakdown included. The people in a slot are told."""
    start = timezone.now().replace(minute=0, second=0, microsecond=0) + timedelta(days=30)
    e, pos = _event(start, start + timedelta(hours=4))
    hour = timedelta(hours=1)
    setup = Slot.objects.create(position=pos, start=start - hour, end=start, kind="setup")
    run = Slot.objects.create(position=pos, start=start, end=start + hour)
    down = Slot.objects.create(
        position=pos, start=start + 4 * hour, end=start + 5 * hour, kind="breakdown"
    )
    SignUp.objects.create(slot=setup, user=member, role="operator")
    OnAirRange.objects.create(event=e, start=start, end=start + 2 * hour)
    opening = Opening.objects.create(event=e, role="operator", opens_at=start - 48 * hour)
    # An opening that has already opened stays open: moving it would close the role again.
    opened = timezone.now().replace(microsecond=0) - 48 * hour
    fired = Opening.objects.create(event=e, role="mentor", opens_at=opened)
    year = timedelta(days=365)
    with django_capture_on_commit_callbacks(execute=True):
        r = _span(_captain_client(officer, e), e, start + year, start + 4 * hour + year)
    assert r.status_code == 302
    for slot, was in ((setup, start - hour), (run, start), (down, start + 4 * hour)):
        slot.refresh_from_db()
        assert (slot.start, slot.cancelled) == (was + year, False)
    assert list(e.on_air_ranges.values_list("start", "end")) == [
        (start + year, start + 2 * hour + year)
    ]
    opening.refresh_from_db()
    assert opening.opens_at == start - 48 * hour + year
    fired.refresh_from_db()
    assert fired.opens_at == opened
    assert Outbox.objects.filter(user=member, subject__startswith="Slot changed").exists()


def test_a_move_with_a_checked_in_slot_is_refused_with_why_and_saves_nothing(officer, member):
    """A checked-in slot keeps its time, so the event is not moved; the move is not turned into
    a shorter event that quietly cancels the empty slots outside the new hours."""
    start = timezone.now().replace(minute=0, second=0, microsecond=0) + timedelta(days=30)
    e, pos = _event(start, start + timedelta(hours=4))
    hour = timedelta(hours=1)
    held = Slot.objects.create(position=pos, start=start + 2 * hour, end=start + 3 * hour)
    SignUp.objects.create(slot=held, user=member, role="operator", checked_in_at=timezone.now())
    empty = Slot.objects.create(position=pos, start=start, end=start + hour)
    r = _span(_captain_client(officer, e), e, start + hour, start + 5 * hour)
    assert r.status_code == 200
    assert "checked in" in r.content.decode()
    assert "start or the end on its own" in r.content.decode()
    e.refresh_from_db()
    empty.refresh_from_db()
    held.refresh_from_db()
    assert (e.start, empty.cancelled, held.start) == (start, False, start + 2 * hour)


def test_a_shorter_event_still_cancels_only_the_operating_slots_left_outside(officer):
    start = timezone.now().replace(minute=0, second=0, microsecond=0) + timedelta(days=30)
    e, pos = _event(start, start + timedelta(hours=4))
    hour = timedelta(hours=1)
    setup = Slot.objects.create(position=pos, start=start - hour, end=start, kind="setup")
    late = Slot.objects.create(position=pos, start=start + 3 * hour, end=start + 4 * hour)
    _span(_captain_client(officer, e), e, start, start + 2 * hour)
    setup.refresh_from_db()
    late.refresh_from_db()
    assert (setup.start, setup.cancelled, late.cancelled) == (start - hour, False, True)
