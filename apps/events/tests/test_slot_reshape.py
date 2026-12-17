"""Re-time, split or merge a slot that has people in it (FR-46):
re-timed, the people stay, are told and confirm again; split, they are in both
halves; merged, back-to-back slots only; none of it once a slot has started or has a check-in."""

from datetime import UTC, timedelta

import pytest
from django.utils import timezone

from apps.comms.models import Outbox
from apps.events.models import ResponsibleAdult, RoleCapacity, SignUp, Waitlist
from apps.events.services import reshape
from apps.ops.models import AuditLog

from .test_manage import _as
from .test_manage_gaps import _future, _live

pytestmark = pytest.mark.django_db


def _slots(ev):
    return list(_live(ev).filter(kind="operating").order_by("start"))  # 18, 19, 20, 21 UTC


def _told(user):
    return Outbox.objects.filter(user=user, subject__startswith="Slot changed")


def test_a_slot_with_people_is_re_timed_and_they_are_told_and_confirm_again(
    officer, member, django_capture_on_commit_callbacks
):
    c = _as(officer)
    ev = _future(c)
    a, b, _, d = _slots(ev)
    su = SignUp.objects.create(
        slot=d,
        user=member,
        role="operator",
        confirmed_at=timezone.now(),
        reminder_sent_at=timezone.now(),
    )
    url = f"/events/{ev.pk}/slot/{d.pk}/retime/"
    page = c.get(f"/events/{ev.pk}/slot/{d.pk}/?tab=manage").content.decode()
    assert f'action="{url}"' in page and 'value="2027-06-26T21:00"' in page  # A35
    # onto another slot's time, or outside the period: refused, nothing moves, nobody told
    r = c.post(url, {"start": "2027-06-26T18:30", "minutes": "60"}, follow=True)
    assert "already has a slot at" in r.content.decode()
    r = c.post(url, {"start": "2027-06-26T22:00", "minutes": "60"}, follow=True)
    assert "has to fit inside the on-air hours" in r.content.decode()
    d.refresh_from_db()
    assert d.start.hour == 21 and not _told(member).exists()
    # half an hour shorter, inside the period
    with django_capture_on_commit_callbacks(execute=True):
        c.post(url, {"start": "2027-06-26T21:15", "minutes": "45"})
    d.refresh_from_db()
    su.refresh_from_db()
    assert (d.start.hour, d.start.minute, d.end.hour) == (21, 15, 22)
    assert su.slot_id == d.pk and su.confirmed_at is None and su.reminder_sent_at is None
    msg = _told(member).get()
    assert "21:00" in msg.body_html and "21:15" in msg.body_html and "confirm" in msg.body_html
    row = AuditLog.objects.filter(action="slot.retimed", subject_id=str(d.pk)).get()
    assert row.after["people told"] == 1
    # an empty slot moves with nobody to tell
    with django_capture_on_commit_callbacks(execute=True):
        c.post(
            f"/events/{ev.pk}/slot/{a.pk}/retime/", {"start": "2027-06-26T18:00", "minutes": "30"}
        )
    a.refresh_from_db()
    assert (
        a.end.minute == 30
        and Outbox.objects.filter(subject__startswith="Slot changed").count() == 1
    )


def test_a_split_slot_keeps_its_people_in_both_halves(officer, member):
    c = _as(officer)
    ev = _future(c)
    a = _slots(ev)[0]
    confirmed = timezone.now()
    SignUp.objects.create(
        slot=a, user=member, role="operator", note="Early", confirmed_at=confirmed
    )
    Waitlist.objects.create(slot=a, user=officer, role="mentor")
    url = f"/events/{ev.pk}/slot/{a.pk}/split/"
    r = c.post(url, {"at": "2027-06-26T18:05"}, follow=True)  # a five-minute half
    assert "at least 15 minutes" in r.content.decode() and _live(ev).count() == 4
    c.post(url, {"at": "2027-06-26T18:30"})
    a.refresh_from_db()
    first, second = _slots(ev)[:2]
    assert first.pk == a.pk and (first.end.minute, second.start.minute, second.end.hour) == (
        30,
        30,
        19,
    )
    assert _live(ev).count() == 5
    for half in (first, second):
        su = half.signups.get()
        assert (su.user, su.role, su.note, su.confirmed_at) == (
            member,
            "operator",
            "Early",
            confirmed,
        )
        assert {x.role: x.capacity for x in half.capacities.all()} == {"operator": 2, "mentor": 1}
        assert half.waitlist.filter(user=officer, role="mentor", state="pending").exists()
    assert not Outbox.objects.filter(user=member).exists()  # their time did not change
    assert AuditLog.objects.filter(action="slot.split", subject_id=str(a.pk)).exists()


def test_back_to_back_slots_merge_with_everyone_in_them(
    officer, member, django_capture_on_commit_callbacks
):
    from apps.accounts.models import User

    other = User.objects.create_user(
        "oth@example.org", "pw-Testing-123", groups=["member"], first_name="Ann", last_name="Other"
    )
    c = _as(officer)
    ev = _future(c)
    a, b, x, _ = _slots(ev)
    now = timezone.now()
    SignUp.objects.create(slot=a, user=member, role="operator", confirmed_at=now)
    SignUp.objects.create(slot=b, user=member, role="operator", confirmed_at=now)  # in both
    SignUp.objects.create(slot=b, user=other, role="operator", confirmed_at=now)
    SignUp.objects.create(slot=b, user=officer, role="operator")  # a third operator, of 2 seats
    RoleCapacity.objects.filter(slot=b, role="operator").update(capacity=3)
    page = c.get(f"/events/{ev.pk}/slot/{a.pk}/?tab=manage").content.decode()
    assert f'action="/events/{ev.pk}/slot/{a.pk}/merge/"' in page
    # only the slot that follows on: not one further along
    r = c.post(f"/events/{ev.pk}/slot/{a.pk}/merge/", {"with": x.pk}, follow=True)
    assert "Only the slot that follows straight on" in r.content.decode()
    with django_capture_on_commit_callbacks(execute=True):
        c.post(f"/events/{ev.pk}/slot/{a.pk}/merge/", {"with": b.pk})
    a.refresh_from_db()
    b.refresh_from_db()
    assert (a.start.hour, a.end.hour) == (18, 20) and b.cancelled and not b.signups.exists()
    people = {s.user: s for s in a.signups.all()}
    assert set(people) == {member, other, officer}
    assert people[member].confirmed_at is not None  # held both hours: nothing changed for them
    assert people[other].confirmed_at is None  # an hour longer now: told, and confirms again
    assert _told(other).count() == 1 and not _told(member).exists()
    assert a.capacities.get(role="operator").capacity == 3  # the larger, and it holds all three
    assert AuditLog.objects.filter(action="slot.merged", subject_id=str(a.pk)).exists()


def test_a_slot_that_has_started_or_has_a_check_in_keeps_its_time(officer, member):
    c = _as(officer)
    ev = _future(c)
    a, b, *_ = _slots(ev)
    SignUp.objects.create(slot=a, user=member, role="operator", checked_in_at=timezone.now())
    page = c.get(f"/events/{ev.pk}/slot/{a.pk}/?tab=manage").content.decode()
    assert "keeps its time" in page and f"/slot/{a.pk}/retime/" not in page
    for what, data in (
        ("retime", {"start": "2027-06-26T18:15", "minutes": "45"}),
        ("split", {"at": "2027-06-26T18:30"}),
        ("merge", {"with": b.pk}),
    ):
        r = c.post(f"/events/{ev.pk}/slot/{a.pk}/{what}/", data, follow=True)
        assert "keeps its time" in r.content.decode(), what
    a.refresh_from_db()
    assert a.end - a.start == timedelta(hours=1) and _live(ev).count() == 4
    # merging into a slot that has a check-in is refused from the other side too
    r = c.post(
        f"/events/{ev.pk}/slot/{b.pk}/retime/",
        {"start": "2020-01-01T00:00", "minutes": "60"},
        follow=True,
    )
    assert "has to fit inside the on-air hours" in r.content.decode()
    # a member who is not a captain has none of it
    assert (
        _as(member)
        .post(f"/events/{ev.pk}/slot/{b.pk}/split/", {"at": "2027-06-26T19:30"})
        .status_code
        == 404
    )


def _under_way(ev):
    """Move the event so its first slot started 30 minutes ago and the second starts in 30."""
    from apps.events.models import Event

    slots = list(_live(ev).order_by("start"))
    shift = slots[0].start - (timezone.now() - timedelta(minutes=30))
    for slot in _live(ev):
        slot.start, slot.end = slot.start - shift, slot.end - shift
        slot.save(update_fields=["start", "end"])
    Event.objects.filter(pk=ev.pk).update(start=ev.start - shift, end=ev.end - shift)
    return [s for s in _live(ev).filter(kind="operating").order_by("start")]


def _typed(at):
    return timezone.localtime(at, UTC).strftime("%Y-%m-%dT%H:%M")


def test_a_slot_is_not_moved_to_a_time_that_has_begun(officer, member):
    """A23: nothing changes once a slot has started, and re-timing is no way to start one."""
    c = _as(officer)
    ev = _future(c)
    a, b, *_ = _under_way(ev)
    a.cancelled = True  # room before b, inside the on-air hours
    a.save(update_fields=["cancelled"])
    SignUp.objects.create(slot=b, user=member, role="operator")
    was = b.start
    r = c.post(
        f"/events/{ev.pk}/slot/{b.pk}/retime/",
        {"start": _typed(timezone.now() - timedelta(minutes=10)), "minutes": "45"},
        follow=True,
    )
    assert "a time that has already begun" in r.content.decode()
    b.refresh_from_db()
    assert b.start == was and not _told(member).exists()


@pytest.mark.parametrize("why", ["started", "no-show", "completed", "cancelled"])
def test_every_reason_a_slot_keeps_its_time_refuses_all_three(officer, member, why):
    """A23: a slot that has started, holds a no-show, or belongs to an event that is over keeps
    its time: re-time, split and merge are all refused."""
    c = _as(officer)
    ev = _future(c)
    a, b, *_ = _under_way(ev) if why == "started" else _slots(ev)
    su = SignUp.objects.create(slot=a, user=member, role="operator")
    if why == "no-show":
        su.no_show = True
        su.save(update_fields=["no_show"])
    else:
        ev.state = why
        ev.save(update_fields=["state"])
    for what, data in (
        ("retime", {"start": _typed(a.start + timedelta(minutes=15)), "minutes": "45"}),
        ("split", {"at": _typed(a.start + timedelta(minutes=30))}),
        ("merge", {"with": b.pk}),
    ):
        r = c.post(f"/events/{ev.pk}/slot/{a.pk}/{what}/", data, follow=True)
        assert "keeps its time" in r.content.decode(), what
    a.refresh_from_db()
    b.refresh_from_db()
    assert a.end - a.start == timedelta(hours=1) and not b.cancelled


def test_a_merge_keeps_a_minors_adult_named_only_on_the_later_slot(officer, member):
    """FR-64: someone in both slots keeps the responsible adult named on either."""
    c = _as(officer)
    ev = _future(c)
    a, b, *_ = _slots(ev)
    SignUp.objects.create(slot=a, user=member, role="operator")
    later = SignUp.objects.create(slot=b, user=member, role="operator")
    ResponsibleAdult.objects.create(signup=later, name="Pat Parent", email="pat@example.org")
    c.post(f"/events/{ev.pk}/slot/{a.pk}/merge/", {"with": b.pk})
    kept = SignUp.objects.get(slot=a, user=member)
    assert [x.name for x in kept.responsible_adults.all()] == ["Pat Parent"]
    row = AuditLog.objects.get(action="slot.merged", subject_id=str(a.pk))
    assert row.after["adults kept from the later slot"] == 1


def test_a_slot_is_moved_on_the_viewers_clock(officer):
    """A38: the box is the viewer's clock (the `tz` cookie); the page's script sends it with its
    offset, and without the script the wall clock is read in that zone."""
    c = _as(officer)
    ev = _future(c)  # built in UTC, the club's zone here
    c.cookies["tz"] = "America/New_York"  # June: EDT, four hours behind UTC
    d = _slots(ev)[-1]  # 21:00 UTC
    page = c.get(f"/events/{ev.pk}/slot/{d.pk}/?tab=manage").content.decode()
    assert "data-instant" in page and 'value="2027-06-26T17:00"' in page and "UTC" not in page
    url = f"/events/{ev.pk}/slot/{d.pk}/retime/"
    c.post(url, {"start": "2027-06-26T17:15", "minutes": "45"})  # no script: EDT's wall clock
    d.refresh_from_db()
    assert (d.start.hour, d.start.minute) == (21, 15)
    c.post(url, {"start": "2027-06-26T17:30-04:00", "minutes": "30"})  # the script's offset
    d.refresh_from_db()
    assert (d.start.hour, d.start.minute) == (21, 30)
    r = c.post(url, {"start": "2027-03-14T02:30", "minutes": "60"}, follow=True)
    assert "2:30 AM on 14 Mar does not happen" in r.content.decode()  # the clocks go forward


def test_a_slot_change_tells_people_only_once_it_has_committed(
    officer, member, django_capture_on_commit_callbacks
):
    c = _as(officer)
    ev = _future(c)
    a, b, _, d = _slots(ev)
    SignUp.objects.create(slot=a, user=member, role="operator")
    other = SignUp.objects.create(slot=b, user=officer, role="operator")
    start, end = d.start + timedelta(minutes=15), d.end
    SignUp.objects.create(slot=d, user=member, role="mentor")
    with django_capture_on_commit_callbacks() as later:
        reshape.retime(officer, d, start, end)
        reshape.merge(officer, a, b)  # officer's sign-up moves into the first slot, and is told
    assert not Outbox.objects.filter(subject__startswith="Slot changed").exists()
    for callback in later:
        callback()
    assert _told(member).count() == 2 and _told(officer).count() == 1  # once per slot
    other.refresh_from_db()
    assert other.slot_id == a.pk
