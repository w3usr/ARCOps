"""Reminders (FR-72, FR-100), warnings and notes (FR-73, FR-110), no-shows (FR-113),
cancellation and move notices (FR-56, FR-58, FR-74, FR-91), and the digest (FR-79)."""

import re
from datetime import timedelta

import pytest
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import Client
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.services import set_access
from apps.comms.models import Outbox
from apps.events.models import (
    Captaincy,
    Event,
    Location,
    Position,
    RoleCapacity,
    SignUp,
    Slot,
    SlotWarning,
)
from apps.events.services import notify
from apps.ops.models import ClubSetting

pytestmark = pytest.mark.django_db


def _user(email, level="member", **kw):
    u = User.objects.create_user(email, "pw-Testing-123", **kw)
    u.groups.set(Group.objects.filter(name=level))
    u.save()
    return u


def _event(start, hours=2, captain=None, title="Test Contest"):
    e = Event.objects.create(
        title=title, state=Event.State.PUBLISHED, kbyg_html="<p>Bring a headset.</p>"
    )
    e.start, e.end = start, start + timedelta(hours=hours)
    e.save(update_fields=["start", "end"])
    loc = Location.objects.create(event=e, name="Club station")
    pos = Position.objects.create(location=loc, name="Run")
    slots = []
    for h in range(hours):
        s = Slot.objects.create(
            position=pos, start=start + timedelta(hours=h), end=start + timedelta(hours=h + 1)
        )
        for role, n in (("operator", 2), ("mentor", 1), ("observer", 2)):
            RoleCapacity.objects.create(slot=s, role=role, capacity=n)
        slots.append(s)
    if captain:
        Captaincy.objects.create(event=e, user=captain)
    return e, slots


def _msgs(user, category=None):
    qs = Outbox.objects.filter(user=user)
    return qs.filter(category=category) if category else qs


def test_reminder_goes_once_inside_the_window_with_the_right_content_and_a_working_token():
    now = timezone.now()
    cap = _user(
        "cap@example.org",
        "officer",
        first_name="Cap",
        last_name="Tain",
        cell_phone="555-0100",
    )
    mem = _user("mem@example.org", first_name="Mo", last_name="Member", callsign="N0MEM")
    other = _user("oth@example.org", first_name="Ann", last_name="Other")
    e, slots = _event(now + timedelta(hours=25, minutes=30), captain=cap)
    su = SignUp.objects.create(slot=slots[0], user=mem, role="operator")
    SignUp.objects.create(slot=slots[0], user=other, role="observer")
    assert notify.send_reminders(now) == {"sent": 0}  # 25.5 h out: not yet
    later = now + timedelta(hours=2)
    assert notify.send_reminders(later)["sent"] == 2
    assert notify.send_reminders(later + timedelta(minutes=15))["sent"] == 0  # once only
    m = _msgs(mem, "reminder").get()
    body = m.body_html
    assert (
        "Operator" in body
        and "Bring a headset" in body
        and "Cap Tain" in body
        and "555-0100" in body
    )
    assert "Ann" in body and "Confirm you will be there" in body and "I cannot make it" in body
    # A role reaches the reader as the club's label, not its stored key
    assert "as <strong>Operator</strong>" in body
    su.refresh_from_db()
    assert su.reminder_sent_at is not None and su.confirmed_at is None
    import re

    link = re.search(r'href="([^"]*?/events/confirm/[^"]+)"', body).group(1)
    path = link[link.index("/events/") :]
    c = Client()  # signed out
    # Addendum A59: opening the link, as a mail filter checking it does, confirms nothing.
    r = c.get(path)
    assert (
        r.status_code == 200 and b'<form method="post"' in r.content and b">Confirm<" in r.content
    )
    su.refresh_from_db()
    assert su.confirmed_at is None
    r = c.post(path)
    assert r.status_code == 200 and b"Confirmed, thank you" in r.content
    su.refresh_from_db()
    assert su.confirmed_at is not None
    r = c.get(path)
    assert b"Already confirmed" in r.content
    r = c.get(path[:-3] + "xyz/")
    assert r.status_code == 410 and b"no longer valid" in r.content


def test_a_reminder_time_above_72_hours_is_sent_at_that_time():
    """An event set to remind 96 hours ahead sends its reminder at 90 hours out, where the job
    used to look 72 hours only."""
    now = timezone.now()
    cap = _user("cap@example.org", "officer", first_name="Cap", last_name="Tain")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    e, slots = _event(now + timedelta(hours=90), captain=cap)
    e.reminder_hours_before = 96
    e.save(update_fields=["reminder_hours_before"])
    SignUp.objects.create(slot=slots[0], user=mem, role="operator")
    assert notify.send_reminders(now)["sent"] == 1


def test_reminder_escapes_contest_fields_and_names_only_advisors():
    """A captain's contest details reach every participant's mail, so they are escaped; and a
    sysadmin is not named as a faculty advisor for being a superuser."""
    now = timezone.now()
    _user("adv@example.org", "advisor", first_name="Dee", last_name="Visor")
    User.objects.create_superuser(
        "root@example.org", "pw-Testing-123", first_name="Ada", last_name="Root"
    )
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    e, slots = _event(now + timedelta(hours=23))
    e.contest_fields = {"exchange": '<a href="https://evil.example">RST</a>', "mode": "<b>CW</b>"}
    e.save()
    SignUp.objects.create(slot=slots[0], user=mem, role="operator")
    notify.send_reminders(now)
    body = _msgs(mem, "reminder").get().body_html
    assert '<a href="https://evil.example">' not in body and "<b>CW</b>" not in body
    assert "&lt;b&gt;CW&lt;/b&gt;" in body
    assert "Dee Visor" in body and "Ada Root" not in body


def test_a_reminder_link_does_its_one_thing_for_the_time_it_was_sent_and_not_when_locked():
    """FR-100: Confirm and I cannot make it each carry their own token, and a slot moved since the
    reminder asks again, so the old link no longer answers. FR-44: on a locked roster the cannot
    link changes nothing and names the captains."""
    now = timezone.now()
    cap = _user("cap@example.org", "officer", first_name="Cap", last_name="Tain")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    e, slots = _event(now + timedelta(hours=5), captain=cap)
    su = SignUp.objects.create(slot=slots[0], user=mem, role="operator")
    c = Client()
    confirm, cannot = notify.confirm_token(su), notify.confirm_token(su, "cannot")
    assert c.post(f"/events/cannot/{confirm}/").status_code == 410  # a confirm link cancels nothing
    assert c.get(f"/events/confirm/{cannot}/").status_code == 410
    assert SignUp.objects.filter(pk=su.pk).exists()
    slot = su.slot
    Slot.objects.filter(pk=slot.pk).update(start=slot.start + timedelta(minutes=30))
    assert c.get(f"/events/confirm/{confirm}/").status_code == 410  # the old time's link
    su = SignUp.objects.get(pk=su.pk)
    assert c.get(f"/events/confirm/{notify.confirm_token(su)}/").status_code == 200
    Event.objects.filter(pk=e.pk).update(state=Event.State.LOCKED)
    r = c.post(f"/events/cannot/{notify.confirm_token(su, 'cannot')}/")
    assert r.status_code == 409 and "Cap" in r.content.decode()
    assert SignUp.objects.filter(pk=su.pk).exists()


def test_cannot_make_it_token_cancels_and_tells_the_captains_late(monkeypatch):
    now = timezone.now()
    cap = _user("cap@example.org", "officer", first_name="Cap", last_name="Tain")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    e, slots = _event(now + timedelta(hours=5), captain=cap)
    su = SignUp.objects.create(slot=slots[0], user=mem, role="operator")
    token = notify.confirm_token(su, "cannot")
    c = Client()
    # Signed out, the warning and the order are the signed-in page's: Careful, then the safe
    # option first.
    from types import SimpleNamespace

    with monkeypatch.context() as m:
        broken = SimpleNamespace(label="Not viable", reasons=["nobody with station access"])
        m.setattr("apps.events.views.would_break", lambda slot, su: broken)
        body = c.get(f"/events/cannot/{token}/").content.decode()
    assert '<p class="msg warning"><span class="lvl">Careful:</span> without you' in body
    assert 'class="banner"' not in body and 'class="danger"' in body
    assert body.index("Keep it") < body.index("Cancel my sign-up")
    r = c.get(f"/events/cannot/{token}/")
    assert r.status_code == 200 and b"Cannot make it" in r.content
    r = c.post(f"/events/cannot/{token}/")
    assert r.status_code == 200 and b"Sign-up canceled" in r.content
    assert not SignUp.objects.filter(pk=su.pk).exists()
    m = _msgs(cap, "cancellation").get()
    assert "Late cancellation" in m.subject and "Mo" in m.subject


def test_member_cancel_outside_cutoff_is_not_late_and_captain_removal_tells_the_member():
    now = timezone.now()
    cap = _user("cap@example.org", "officer", first_name="Cap", last_name="Tain")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    e, slots = _event(now + timedelta(days=3), captain=cap)
    su = SignUp.objects.create(slot=slots[0], user=mem, role="observer")
    c = Client()
    c.force_login(mem)
    c.post(f"/events/signup/{su.pk}/cancel/", {"confirmed": "yes"})
    m = _msgs(cap, "cancellation").get()
    assert m.subject.startswith("Cancellation:") and "Late" not in m.subject
    assert "canceled their Observer sign-up" in m.body_html
    su2 = SignUp.objects.create(slot=slots[1], user=mem, role="observer")
    c.force_login(cap)
    # FR-58: a removal with no reason is refused by the server, not only by the form's
    # `required` attribute (stripped here)
    r = c.post(f"/events/signup/{su2.pk}/cancel/", {"confirmed": "yes", "reason": "  "})
    assert r.url == f"/events/signup/{su2.pk}/remove/" and SignUp.objects.filter(pk=su2.pk).exists()
    assert not _msgs(mem, "moved").exists()
    c.post(f"/events/signup/{su2.pk}/cancel/", {"confirmed": "yes", "reason": "double booked"})
    m = _msgs(mem, "moved").get()
    assert (
        "removed" in m.subject and "double booked" in m.body_html and "as Observer" in m.body_html
    )


def test_captain_assign_tells_the_member_and_slot_and_event_cancel_tell_everyone():
    now = timezone.now()
    cap = _user("cap@example.org", "officer", first_name="Cap", last_name="Tain")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    e, slots = _event(now + timedelta(days=3), captain=cap)
    c = Client()
    c.force_login(cap)
    c.post(f"/events/{e.pk}/slot/{slots[0].pk}/assign/", {"user": mem.pk, "role": "observer"})
    assigned = _msgs(mem, "moved").get()
    assert "signed up" in assigned.subject and "as Observer" in assigned.body_html
    # slot cancel with a person: refused without confirmation, done with it
    c.post(f"/events/slot/{slots[0].pk}/toggle/", {"what": "cancel"})
    assert Slot.objects.get(pk=slots[0].pk).cancelled is False
    c.post(f"/events/slot/{slots[0].pk}/toggle/", {"what": "cancel", "confirmed": "yes"})
    assert Slot.objects.get(pk=slots[0].pk).cancelled is False  # nor without a reason
    c.post(
        f"/events/slot/{slots[0].pk}/toggle/",
        {"what": "cancel", "confirmed": "yes", "reason": "storm"},
    )
    s0 = Slot.objects.get(pk=slots[0].pk)
    assert s0.cancelled and not s0.signups.exists()
    m = _msgs(mem, "cancellation").get()
    assert "Slot canceled" in m.subject and "storm" in m.body_html
    SignUp.objects.create(slot=slots[1], user=mem, role="observer")
    c.post(f"/events/{e.pk}/cancel/", {"confirm": "yes", "reason": "no operators"})
    assert Event.objects.get(pk=e.pk).state == Event.State.CANCELLED
    assert any(
        "Event canceled" in x.subject and "no operators" in x.body_html
        for x in _msgs(mem, "cancellation")
    )


def test_access_removed_withdraws_future_signups_and_tells_the_captains():
    now = timezone.now()
    cap = _user("cap@example.org", "officer", first_name="Cap", last_name="Tain")
    sysadmin = _user("s@example.org", "sysadmin")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    e, slots = _event(now + timedelta(days=2), captain=cap)
    SignUp.objects.create(slot=slots[0], user=mem, role="observer")
    SignUp.objects.create(slot=slots[1], user=mem, role="observer")
    set_access(sysadmin, mem, [], "graduated")
    assert not SignUp.objects.filter(user=mem).exists()
    m = _msgs(cap, "moved").get()
    assert "lost access" in m.subject and "2 sign-up" in m.subject


def test_warnings_go_to_people_and_captains_once_per_state_and_carry_late_notes():
    now = timezone.now()
    cap = _user("cap@example.org", "officer", first_name="Cap", last_name="Tain")
    new = _user("new@example.org", first_name="Newt", last_name="Person")
    e, slots = _event(now + timedelta(hours=30), captain=cap)
    SignUp.objects.create(slot=slots[0], user=new, role="observer", note="running 10 minutes late")
    r = notify.send_warnings(now)
    assert r["slots_warned"] == 1 and r["captains_told"] == 1
    assert "needs help" in _msgs(new, "warning").get().subject
    capmsg = _msgs(cap, "warning").get()
    assert (
        "1 slot(s) need attention" in capmsg.subject
        and "running 10 minutes late" in capmsg.body_html
    )
    assert notify.send_warnings(now + timedelta(hours=1))["slots_warned"] == 0  # rate limit
    assert (
        notify.send_warnings(now + timedelta(hours=13))["slots_warned"] == 1
    )  # same state, 12 h later
    assert SlotWarning.objects.filter(slot=slots[0]).count() == 2
    # a slot inside 24 h with an unconfirmed sign-up is flagged even when viable
    call_command("notify_warnings", "--now", now.isoformat())


def test_the_captains_get_notes_given_inside_the_48_hours_before_the_slot():
    """FR-110: the 48 hours count back from the slot's start, not from the job's run."""
    now = timezone.now()
    cap = _user("cap@example.org", "officer", first_name="Cap", last_name="Tain")
    early = _user("early@example.org", first_name="Early", last_name="Bird")
    late = _user("late@example.org", first_name="Late", last_name="Comer")
    e, slots = _event(now + timedelta(hours=30), captain=cap)
    for who, note, before in ((early, "an old note", 70), (late, "a fresh note", 40)):
        su = SignUp.objects.create(slot=slots[0], user=who, role="observer", note=note)
        SignUp.objects.filter(pk=su.pk).update(created=slots[0].start - timedelta(hours=before))
    notify.send_warnings(now)
    body = _msgs(cap, "warning").get().body_html
    assert "a fresh note" in body and "an old note" not in body


def test_a_member_edits_their_note_to_the_captains_after_signing_up():
    """FR-110: a note is "entered at sign-up and editable by the member afterwards"; saving it
    keeps when, for the digest, and the audit log keeps what it said before."""
    from django.urls import reverse

    from apps.ops.models import AuditLog

    now = timezone.now()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    other = _user("other@example.org", first_name="Ot", last_name="Her")
    e, slots = _event(now + timedelta(days=5))
    su = SignUp.objects.create(slot=slots[0], user=mem, role="observer", note="first CW contest")
    c = Client()
    c.force_login(mem)
    page = c.get(f"/events/{e.pk}/slot/{slots[0].pk}/").content.decode()
    assert 'value="first CW contest"' in page and ">Save note<" in page
    url = reverse("signup_note", args=[su.pk])
    r = c.post(url, {"note": "running 10 minutes late"}, follow=True)
    su.refresh_from_db()
    assert su.note == "running 10 minutes late" and su.note_at is not None
    assert "Saved. The captains see your note." in r.content.decode()
    row = AuditLog.objects.get(action="signup.note_changed")
    assert row.before == {"note": "first CW contest"} and row.after == {
        "note": "running 10 minutes late"
    }
    other_c = Client()
    other_c.force_login(other)
    assert other_c.post(url, {"note": "not mine"}).status_code == 404
    Event.objects.filter(pk=e.pk).update(state=Event.State.LOCKED)  # FR-44: no member changes
    c.post(url, {"note": "changed while locked"})
    su.refresh_from_db()
    assert su.note == "running 10 minutes late"


def test_a_note_changed_inside_the_48_hours_reaches_the_captains():
    """FR-110: a note added or changed inside the 48 hours before the slot rides along, even on
    a sign-up made earlier."""
    now = timezone.now()
    cap = _user("cap@example.org", "officer", first_name="Cap", last_name="Tain")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    e, slots = _event(now + timedelta(hours=30), captain=cap)
    su = SignUp.objects.create(slot=slots[0], user=mem, role="observer", note="an old note")
    SignUp.objects.filter(pk=su.pk).update(created=slots[0].start - timedelta(hours=70))
    c = Client()
    c.force_login(mem)
    c.post(f"/events/signup/{su.pk}/note/", {"note": "now running late"})
    notify.send_warnings(now)
    assert "now running late" in _msgs(cap, "warning").get().body_html


def test_no_show_notice_goes_once_to_captains():
    now = timezone.now()
    cap = _user("cap@example.org", "officer", first_name="Cap", last_name="Tain")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    e, slots = _event(now - timedelta(minutes=20), captain=cap)
    su = SignUp.objects.create(
        slot=slots[0], user=mem, role="observer", confirmed_at=now - timedelta(days=1)
    )
    assert notify.notify_no_shows(now) == 1
    assert notify.notify_no_shows(now + timedelta(minutes=5)) == 0
    m = _msgs(cap, "warning").get()
    assert "Not checked in" in m.subject and "Mo" in m.subject
    su.refresh_from_db()
    assert su.no_show_notified_at is not None


def test_captain_can_check_a_member_in_from_the_slot_page():
    now = timezone.now()
    cap = _user("cap@example.org", "officer", first_name="Cap", last_name="Tain")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    e, slots = _event(now - timedelta(minutes=10), captain=cap)
    su = SignUp.objects.create(slot=slots[0], user=mem, role="observer")
    c = Client()
    c.force_login(cap)
    body = c.get(f"/events/{e.pk}/slot/{slots[0].pk}/").content.decode()
    assert ">Check in<" in body
    r = c.post(f"/events/signup/{su.pk}/checkin/")
    su.refresh_from_db()
    assert su.checked_in_at is not None and su.checked_in_by == cap
    # Back to the slot for the next person, not the captain's own My schedule
    assert r["Location"] == f"/events/{e.pk}/slot/{slots[0].pk}/"


def test_digest_lists_events_open_slots_and_own_commitments():
    now = timezone.now()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    e, slots = _event(now + timedelta(days=3), title="Fall Sprint")
    SignUp.objects.create(slot=slots[0], user=mem, role="observer")
    r = notify.send_digest(now)
    assert r["members"] == 1 and r["events"] == 1
    m = _msgs(mem, "digest").get()
    assert "Fall Sprint" in m.body_html and "1 open" in m.body_html and "as Observer" in m.body_html
    ClubSetting.objects.update_or_create(key="club.short_name", defaults={"value": "Test ARC"})
    call_command("digest_weekly", "--now", now.isoformat())


def test_digest_lists_an_event_with_no_end_without_its_time():
    """An event with a start and no end failed the digest where its time was written."""
    now = timezone.now()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    e, slots = _event(now + timedelta(days=3), title="Open Ended")
    Event.objects.filter(pk=e.pk).update(end=None)
    SignUp.objects.create(slot=slots[0], user=mem, role="observer")
    assert notify.send_digest(now)["events"] == 1
    assert "Open Ended" in _msgs(mem, "digest").get().body_html


def test_keep_it_from_the_reminder_says_nothing_changed_without_a_sign_in():
    """Signed out, Keep it on Cannot make it? led to My schedule, which asks for a sign-in, so a
    member who only wanted their slot was never told that nothing changed."""
    now = timezone.now()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    e, slots = _event(now + timedelta(hours=20))
    su = SignUp.objects.create(slot=slots[0], user=mem, role="operator")
    token = notify.confirm_token(su, "cannot")
    c = Client()
    page = c.get(f"/events/cannot/{token}/").content.decode()
    assert re.search(r'href="\?kept=1"[^>]*>Keep it</a>', page)
    r = c.get(f"/events/cannot/{token}/?kept=1")
    body = r.content.decode()
    assert (
        r.status_code == 200
        and "Nothing changed" in body
        and "Sign in" not in body.split("<main")[1][:600]
    )
    assert "you are still down as <strong>Operator</strong>" in body
    assert "Open My schedule" in body  # the page's one name
    su.refresh_from_db()
    assert su.confirmed_at is None, "keeping a slot is not confirming attendance"


def _local_morning(days_ahead: int, hour: int = 10):
    """`hour` o'clock in the club's zone, `days_ahead` days from today there."""
    from datetime import datetime
    from zoneinfo import ZoneInfo

    ClubSetting.objects.update_or_create(
        key="club.timezone", defaults={"value": "America/New_York"}
    )
    zone = ZoneInfo("America/New_York")
    d = timezone.now().astimezone(zone).date() + timedelta(days=days_ahead)
    return datetime(d.year, d.month, d.day, hour, tzinfo=zone)


def test_a_days_slots_come_in_one_reminder_and_the_next_day_in_another():
    """Functional addendum A49: one reminder per member, event and club-local day."""
    import re

    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    start = _local_morning(3)
    e, slots = _event(start, hours=3, title="Sweepstakes")
    sunday = Slot.objects.create(
        position=slots[0].position,
        start=start + timedelta(days=1),
        end=start + timedelta(days=1, hours=1),
    )
    for s in (*slots, sunday):
        SignUp.objects.create(slot=s, user=mem, role="operator")
    assert notify.send_reminders(start - timedelta(hours=25))["sent"] == 0
    assert notify.send_reminders(start - timedelta(hours=23))["sent"] == 1
    m = _msgs(mem, "reminder").get()
    assert "3 slots" in m.subject and m.body_html.count("I cannot make this one") == 3
    assert m.body_html.count("Bring a headset") == 1  # the shared text once
    assert set(
        SignUp.objects.filter(reminder_sent_at__isnull=False).values_list("slot", flat=True)
    ) == {s.pk for s in slots}
    # The second day's slot is a day of its own, and alone reads as the single reminder.
    assert notify.send_reminders(start + timedelta(hours=2))["sent"] == 1
    assert "Confirm you will be there" in _msgs(mem, "reminder").latest("pk").body_html

    # Confirm all, signed out; a slot moved since the reminder is left out and asks again.
    slots[2].start += timedelta(minutes=30)
    slots[2].end += timedelta(minutes=30)
    slots[2].save()
    link = re.search(r'href="[^"]*(/events/confirm-all/[^"]+)"', m.body_html).group(1)
    r = Client().get(link)  # opening it confirms nothing (A59)
    assert (
        r.status_code == 200 and b'<form method="post"' in r.content and b">Confirm<" in r.content
    )
    assert not SignUp.objects.filter(confirmed_at__isnull=False).exists()
    r = Client().post(link)
    assert r.status_code == 200 and b"Confirmed, thank you" in r.content
    assert b"1 slot from the reminder changed" in r.content
    confirmed = SignUp.objects.filter(confirmed_at__isnull=False).values_list("slot", flat=True)
    assert set(confirmed) == {slots[0].pk, slots[1].pk}
    assert b"Already confirmed" in Client().get(link).content
    assert Client().get(link[:-3] + "xyz/").status_code == 410


def test_a_sign_up_made_after_its_days_reminder_still_gets_one():
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    start = _local_morning(3)
    e, slots = _event(start, hours=3)
    SignUp.objects.create(slot=slots[0], user=mem, role="operator")
    SignUp.objects.create(slot=slots[1], user=mem, role="operator")
    assert notify.send_reminders(start - timedelta(hours=23))["sent"] == 1
    SignUp.objects.create(slot=slots[2], user=mem, role="operator")
    assert notify.send_reminders(start - timedelta(hours=22))["sent"] == 1
    late = _msgs(mem, "reminder").latest("pk")
    assert "Confirm you will be there" in late.body_html  # its own, for the one slot
    assert not SignUp.objects.filter(reminder_sent_at__isnull=True).exists()


def test_cannot_make_one_then_confirm_the_rest():
    """A slot the member canceled with its own link is gone, and Confirm all says nothing of it:
    the warning is for a slot that moved, which the member did not do."""
    import re

    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    start = _local_morning(3)
    e, slots = _event(start, hours=3)
    for s in slots:
        SignUp.objects.create(slot=s, user=mem, role="operator")
    notify.send_reminders(start - timedelta(hours=23))
    body = _msgs(mem, "reminder").get().body_html
    cannot = re.findall(r'href="[^"]*(/events/cannot/[^"]+)"', body)
    assert len(cannot) == 3
    c = Client()
    assert c.post(cannot[1]).status_code in (200, 302)
    assert not SignUp.objects.filter(slot=slots[1]).exists()
    link = re.search(r'href="[^"]*(/events/confirm-all/[^"]+)"', body).group(1)
    r = c.post(link)
    assert b"down for 2 slots" in r.content and b"changed or ended" not in r.content
    assert SignUp.objects.filter(confirmed_at__isnull=False).count() == 2


def test_a_minors_day_reminder_reaches_every_guardian_and_names_the_minor():
    """FR-70 and addendum A41, for the day's reminder (A49): one message, to the minor and each
    active guardian, saying whose it is; its confirm-all link works for a guardian acting for
    the minor."""
    import re

    from django.core import mail

    from apps.accounts.guardian import link_guardian

    off = _user("off@example.org", "officer", first_name="Ann", last_name="Officer")
    kid = _user("kid@example.org", first_name="Kim", last_name="Minor", under_18=True)
    mum = _user("mum@example.org", first_name="Pat", last_name="Parent")
    dad = _user("dad@example.org", first_name="Lee", last_name="Parent")
    link_guardian(off, kid, mum)
    link_guardian(off, kid, dad)
    start = _local_morning(3)
    e, slots = _event(start, hours=2)
    for s in slots:
        SignUp.objects.create(slot=s, user=kid, role="observer")
    ClubSetting.objects.update_or_create(key="defaults.email_delivery", defaults={"value": "on"})
    mail.outbox.clear()
    assert notify.send_reminders(start - timedelta(hours=23))["sent"] == 1
    m = _msgs(kid, "reminder").get()
    assert set(m.to_addresses) == {"kid@example.org", "mum@example.org", "dad@example.org"}
    assert m.subject.startswith("[For ") and "2 slots" in m.subject
    assert "This message is for <strong>Kim Minor</strong> (under 18)" in m.body_html
    sent_to = {a for msg in mail.outbox for a in msg.to}
    assert {"mum@example.org", "dad@example.org"} <= sent_to
    link = re.search(r'href="[^"]*(/events/confirm-all/[^"]+)"', m.body_html).group(1)
    # §2.4: signed out, the minor and a guardian look alike, so the link changes nothing there;
    # a guardian signed in and acting for the minor confirms with it.
    assert Client().post(link).status_code == 403
    assert not SignUp.objects.filter(user=kid, confirmed_at__isnull=False).exists()
    c = Client()
    c.force_login(mum)
    c.post(f"/me/wards/{kid.pk}/act/")
    assert b"down for 2 slots" in c.post(link).content
    assert SignUp.objects.filter(user=kid, confirmed_at__isnull=False).count() == 2


def test_canceling_or_completing_an_event_queues_its_mail_for_the_outbox_job(officer, mailoutbox):
    from apps.comms.services import deliver_queued

    ClubSetting.objects.update_or_create(key="defaults.email_delivery", defaults={"value": "on"})
    now = timezone.now()
    mem = _user("queue@example.org", first_name="Qu", last_name="Eue")
    c = Client()
    c.force_login(officer)
    for what, path, data, subject in (
        ("cancel", "cancel", {"confirm": "yes", "reason": "storm"}, "Event canceled"),
        ("complete", "state", {"what": "complete"}, "Event finished early"),
    ):
        e, (slot, _) = _event(now + timedelta(days=3), captain=officer, title=f"Run {what}")
        SignUp.objects.create(slot=slot, user=mem, role="observer")
        c.post(f"/events/{e.pk}/{path}/", data)
        got = Outbox.objects.get(user=mem, subject__startswith=subject)
        assert got.state == Outbox.State.QUEUED and not mailoutbox
        assert deliver_queued() == 1
        got.refresh_from_db()
        assert got.state == Outbox.State.SENT and len(mailoutbox) == 1
        mailoutbox.clear()


def _queries(fn):
    from django.db import connection
    from django.test.utils import CaptureQueriesContext

    with CaptureQueriesContext(connection) as ctx:
        fn()
    return ctx


def test_the_warnings_job_checks_a_slot_at_the_same_cost_however_many_are_in_it():
    """FR-73: everyone's credentials are read at once, not once per person per requirement. The
    second run is inside the 12 hours, so it sends nothing and measures the checking alone."""
    now = timezone.now()
    counts = []
    for n in (2, 6):
        e, slots = _event(now + timedelta(hours=30))
        for i in range(n):
            SignUp.objects.create(
                slot=slots[0], user=_user(f"w{n}-{i}@example.org"), role="observer"
            )
        call_command("notify_warnings", "--now", now.isoformat())
        later = (now + timedelta(hours=1)).isoformat()
        counts.append(len(_queries(lambda at=later: call_command("notify_warnings", "--now", at))))
        e.delete()
    assert counts[0] == counts[1], counts


def test_the_digest_checks_slots_at_the_same_cost_however_many_signed_up():
    """FR-79: as above, for the weekly digest's count of slots still needing people. Those signed
    up are provisional, so the digest goes to the same people either way."""
    now = timezone.now()
    _user("reader@example.org")
    counts = []
    for n in (2, 6):
        e, slots = _event(now + timedelta(days=2))
        for i in range(n):
            SignUp.objects.create(
                slot=slots[0], user=_user(f"d{n}-{i}@example.org", "provisional"), role="observer"
            )
        counts.append(
            len(_queries(lambda: call_command("digest_weekly", "--now", now.isoformat())))
        )
        e.delete()
    assert counts[0] == counts[1], counts


def test_the_digest_reads_the_settings_once_however_many_it_goes_to():
    """FR-79: the job reads each setting once for the run, as a request does, rather than once for
    every member it writes to."""
    now = timezone.now()
    _event(now + timedelta(days=2))
    counts = []
    for n in (2, 6):
        people = [_user(f"r{n}-{i}@example.org") for i in range(n)]
        ctx = _queries(lambda: call_command("digest_weekly", "--now", now.isoformat()))
        counts.append(sum("ops_clubsetting" in q["sql"] for q in ctx.captured_queries))
        User.objects.filter(pk__in=[p.pk for p in people]).delete()
    assert counts[0] == counts[1], counts


def test_a_provisional_readers_reminder_names_nobody_and_gives_the_clubs_address():
    """§2.1, FR-121: someone not yet admitted sees no other names or contact details, in a
    reminder as on the roster: counts by class, no control operator, and the club's address in
    place of the captains' and advisors'. A member's reminder in the same slot is unchanged."""
    now = timezone.now()
    ClubSetting.objects.update_or_create(
        key="club.contact_email", defaults={"value": "club@example.org"}
    )
    cap = _user(
        "cap@example.org", "officer", first_name="Cap", last_name="Tain", cell_phone="555-0100"
    )
    _user("adv@example.org", "advisor", first_name="Dee", last_name="Visor", cell_phone="555-0199")
    mem = _user("mem@example.org", first_name="Ann", last_name="Other", callsign="N0ANN")
    new = _user("new@example.org", "provisional", first_name="Neu", last_name="Comer")
    e, slots = _event(now + timedelta(hours=20), captain=cap)
    SignUp.objects.create(slot=slots[0], user=mem, role="operator")
    SignUp.objects.create(slot=slots[0], user=new, role="observer")
    notify.send_reminders(now)
    body = _msgs(new, "reminder").get().body_html
    for hidden in ("Ann", "N0ANN", "Cap", "Tain", "cap@example.org", "555-0100", "Dee", "555-0199"):
        assert hidden not in body, hidden
    assert "Control operator" not in body
    assert "<strong>With you:</strong> 1 " in body and "club@example.org" in body
    theirs = _msgs(mem, "reminder").get().body_html
    assert (
        "Neu" in theirs and "Cap Tain" in theirs and "555-0100" in theirs and "Dee Visor" in theirs
    )


def test_a_provisional_readers_day_reminder_names_nobody_either():
    """The day's reminder (A49) follows the same rule for each of its slots."""
    cap = _user(
        "cap@example.org", "officer", first_name="Cap", last_name="Tain", cell_phone="555-0100"
    )
    mem = _user("mem@example.org", first_name="Ann", last_name="Other")
    new = _user("new@example.org", "provisional", first_name="Neu", last_name="Comer")
    start = _local_morning(3)
    e, slots = _event(start, hours=2, captain=cap)
    for s in slots:
        SignUp.objects.create(slot=s, user=mem, role="operator")
        SignUp.objects.create(slot=s, user=new, role="observer")
    notify.send_reminders(start - timedelta(hours=23))
    body = _msgs(new, "reminder").get().body_html
    assert "2 slots" in body and "Ann" not in body and "Cap" not in body and "555-0100" not in body
    assert body.count("<strong>With you:</strong> 1 ") == 2


def test_a_locked_rosters_cannot_link_names_no_captain_to_a_provisional_reader():
    """FR-44 sends a late change to a captain; FR-121 keeps their names from someone not yet
    admitted, who is pointed to the club's address instead."""
    now = timezone.now()
    ClubSetting.objects.update_or_create(
        key="club.contact_email", defaults={"value": "club@example.org"}
    )
    cap = _user("cap@example.org", "officer", first_name="Cap", last_name="Tain")
    new = _user("new@example.org", "provisional", first_name="Neu", last_name="Comer")
    e, slots = _event(now + timedelta(hours=5), captain=cap)
    su = SignUp.objects.create(slot=slots[0], user=new, role="observer")
    Event.objects.filter(pk=e.pk).update(state=Event.State.LOCKED)
    r = Client().get(f"/events/cannot/{notify.confirm_token(su, 'cannot')}/")
    body = r.content.decode()
    assert r.status_code == 409 and "Cap" not in body and "club@example.org" in body


def test_a_minors_reminder_links_change_nothing_unless_a_guardian_acts_for_them():
    """§2.4: a member under 18 cannot confirm or cancel. The reminder's links work signed out,
    where the minor cannot be told from a guardian, so they refuse a minor's sign-up there, and
    for a guardian signed in as themselves; acting for the minor, the guardian can."""
    from apps.accounts.guardian import link_guardian

    off = _user("off@example.org", "officer", first_name="Ann", last_name="Officer")
    kid = _user("kid@example.org", first_name="Kim", last_name="Minor", under_18=True)
    mum = _user("mum@example.org", first_name="Pat", last_name="Parent")
    link_guardian(off, kid, mum)
    e, slots = _event(timezone.now() + timedelta(hours=20))
    su = SignUp.objects.create(slot=slots[0], user=kid, role="observer")
    confirm = f"/events/confirm/{notify.confirm_token(su)}/"
    cannot = f"/events/cannot/{notify.confirm_token(su, 'cannot')}/"
    signed_out, as_mum = Client(), Client()
    as_mum.force_login(mum)
    for c in (signed_out, as_mum):
        for path in (confirm, cannot):
            for r in (c.get(path), c.post(path)):
                assert r.status_code == 403 and "ask your guardian" in r.content.decode()
    su.refresh_from_db()
    assert su.confirmed_at is None
    as_mum.post(f"/me/wards/{kid.pk}/act/")
    assert b"Confirmed, thank you" in as_mum.post(confirm).content
    assert b"Sign-up canceled" in as_mum.post(cannot).content
    assert not SignUp.objects.filter(pk=su.pk).exists()
