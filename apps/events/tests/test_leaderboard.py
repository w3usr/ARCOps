"""The leaderboard (functional addendum A61): hours credited as course hours are (FR-124) and QSOs
from each event's uploaded log, over the academic year, with ties sharing a rank."""

import datetime as dt
from zoneinfo import ZoneInfo

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.events.models import Captaincy, Event, Location, LogImport, Position, SignUp, Slot
from apps.events.services.leaderboard import academic_year, board
from apps.events.services.qso_log import import_log, parse_adif, qsos_by_operator
from apps.ops.models import ClubSetting

pytestmark = pytest.mark.django_db

NY = ZoneInfo("America/New_York")


@pytest.fixture(autouse=True)
def _club_in_new_york():
    ClubSetting.objects.update_or_create(
        key="club.timezone", defaults={"value": "America/New_York"}
    )


def _member(name, call="", **extra):
    return User.objects.create_user(
        f"{name}@example.org",
        "pw-Testing-123",
        groups=["member"],
        first_name=name,
        last_name="T",
        callsign=call,
        **extra,
    )


def _event(start):
    ev = Event.objects.create(
        title="Field Day", state="completed", start=start, end=start + dt.timedelta(days=1)
    )
    loc = Location.objects.create(event=ev, name="Station")
    return ev, Position.objects.create(location=loc, name="Run")


def _slot(pos, start, hours=1, kind="operating", cancelled=False):
    return Slot.objects.create(
        position=pos,
        start=start,
        end=start + dt.timedelta(hours=hours),
        kind=kind,
        cancelled=cancelled,
    )


def _attend(slot, user, checked_in=True, no_show=False):
    return SignUp.objects.create(
        slot=slot,
        user=user,
        role="operator",
        checked_in_at=slot.start if checked_in else None,
        no_show=no_show,
    )


def _hours(year):
    return [(rank, u.first_name, h) for rank, u, h in board(year)["hours"]]


# A made-up log: invented callsigns only, the shape N1MM Logger+ exports.
ADIF = """Fixture log, not a real contest
<ADIF_VER:5>3.1.4 <PROGRAMID:6>N1MM+ <EOH>
<CALL:5>K0AAA <BAND:3>20m <MODE:2>CW <OPERATOR:4>N0AN <EOR>
<CALL:5>K0AAA <BAND:3>20m <MODE:2>CW <OPERATOR:4>N0AN <EOR>
<CALL:5>K0AAA <BAND:3>20m <MODE:3>SSB <OPERATOR:4>N0AN <EOR>
<call:5>k0bbb <band:3>40m <mode:2>CW <operator:4>n0an <eor>
<CALL:5>K0CCC <BAND:3>40m <MODE:2>CW <OPERATOR:5>N0ZZZ <EOR>
<CALL:5>K0DDD <BAND:3>40m <MODE:2>CW <EOR>
"""


def test_hours_count_as_course_credit_does():
    ann, bo = _member("ann"), _member("bo")
    start = dt.datetime(2026, 10, 3, 14, tzinfo=dt.UTC)
    _ev, pos = _event(start)
    _attend(_slot(pos, start, 2), ann)
    _attend(_slot(pos, start + dt.timedelta(hours=2), 1, kind="setup"), ann)  # every kind counts
    _attend(_slot(pos, start, 3), bo, no_show=True)  # a no-show scores nothing
    _attend(_slot(pos, start + dt.timedelta(hours=3), 3), bo, checked_in=False)
    _attend(_slot(pos, start + dt.timedelta(hours=6), 3, cancelled=True), bo)
    assert _hours(2026) == [(1, "ann", 3.0)]


def test_the_year_starts_on_the_first_of_august_on_the_clubs_clock():
    ann = _member("ann")
    last_of_july = dt.datetime(2026, 7, 31, 23, 30, tzinfo=NY)
    _ev, pos = _event(last_of_july)
    _attend(_slot(pos, last_of_july), ann)
    _attend(_slot(pos, dt.datetime(2026, 8, 1, 0, 0, tzinfo=NY), 2), ann)
    assert academic_year(last_of_july) == 2025
    assert academic_year(dt.datetime(2026, 8, 1, 0, 0, tzinfo=NY)) == 2026
    assert _hours(2025) == [(1, "ann", 1.0)] and _hours(2026) == [(1, "ann", 2.0)]


def test_ties_share_a_rank_and_some_people_are_left_off():
    start = dt.datetime(2026, 10, 3, 14, tzinfo=dt.UTC)
    _ev, pos = _event(start)
    people = {
        "ann": (_member("ann"), 2),
        "bo": (_member("bo"), 2),
        "cy": (_member("cy"), 1),
        "out": (_member("out", on_leaderboard=False), 5),
        "gone": (_member("gone", archived_at=timezone.now()), 5),
        "del": (_member("del", deleted_at=timezone.now()), 5),
    }
    for user, hours in people.values():
        _attend(_slot(pos, start, hours), user)
    assert _hours(2026) == [(1, "ann", 2.0), (1, "bo", 2.0), (3, "cy", 1.0)]


def test_the_log_is_read_tag_by_tag_and_dupes_count_once():
    records = parse_adif(ADIF)
    assert len(records) == 6 and records[3] == {
        "call": "k0bbb",
        "band": "40m",
        "mode": "CW",
        "operator": "n0an",
    }
    # the second K0AAA on 20 m CW is a dupe; on SSB it is a new contact
    assert qsos_by_operator(records) == ({"N0AN": 3, "N0ZZZ": 1, "": 1}, 1)
    # a value holds what its length says, even a "<"
    assert parse_adif("<CALL:3>A<B<COMMENT:2>hi<EOR>") == [{"call": "A<B", "comment": "hi"}]


def test_a_file_with_no_records_is_refused():
    with pytest.raises(ValueError, match="ADIF"):
        parse_adif("Callsign,Band\nK0AAA,20m\n")


def test_import_credits_members_by_callsign_and_lists_the_rest():
    ann = _member("ann", "N0AN")
    ev, _pos = _event(dt.datetime(2026, 10, 3, 14, tzinfo=dt.UTC))
    log = import_log(ev, ann, ADIF.encode())
    rows = {c.callsign: (c.user, c.qsos) for c in log.counts.all()}
    assert rows == {"N0AN": (ann, 3), "N0ZZZ": (None, 1), "": (None, 1)}
    assert (log.qsos, log.dupes) == (5, 1)
    assert [(rank, u.first_name, n) for rank, u, n in board(2026)["qsos"]] == [(1, "ann", 3)]


def test_a_new_upload_replaces_the_last_and_keeps_its_assignments():
    ann, bo = _member("ann", "N0AN"), _member("bo")
    ev, _pos = _event(dt.datetime(2026, 10, 3, 14, tzinfo=dt.UTC))
    first = import_log(ev, ann, ADIF.encode())
    first.counts.filter(callsign="N0ZZZ").update(user=bo)
    first.counts.filter(callsign="").update(ignored=True)
    again = import_log(ev, ann, ADIF.encode())
    assert LogImport.objects.filter(event=ev).count() == 1
    rows = {c.callsign: (c.user, c.ignored) for c in again.counts.all()}
    assert rows["N0ZZZ"] == (bo, False) and rows[""] == (None, True)
    assert [(u.first_name, n) for _r, u, n in board(2026)["qsos"]] == [("ann", 3), ("bo", 1)]


def test_members_see_the_board_and_provisional_members_do_not():
    ann = _member("ann", "N0AN")
    start = timezone.now() - dt.timedelta(days=1)
    _ev, pos = _event(start)
    _attend(_slot(pos, start), ann)
    c = Client()
    c.force_login(ann)
    page = c.get(reverse("leaderboard"))
    assert page.status_code == 200 and "ann N0AN" in page.content.decode()
    prov = User.objects.create_user("p@example.org", "x", groups=["provisional"], first_name="P")
    c.force_login(prov)
    assert c.get(reverse("leaderboard")).status_code == 404
    assert Client().get(reverse("leaderboard")).status_code == 302  # to sign in


def test_a_captain_uploads_the_log_and_assigns_a_call():
    ann, bo, cap = _member("ann", "N0AN"), _member("bo"), _member("cap")
    ev, _pos = _event(timezone.now() - dt.timedelta(days=1))
    Captaincy.objects.create(event=ev, user=cap)
    c = Client()
    c.force_login(bo)
    assert c.get(reverse("event_log", args=[ev.pk])).status_code == 404  # not their event
    c.force_login(cap)
    url = reverse("event_log", args=[ev.pk])
    read = c.post(url, {"log": SimpleUploadedFile("fd.adi", ADIF.encode())}, follow=True)
    assert "Log read: 5 QSOs, 1 dupe left out." in read.content.decode()
    stray = ev.log_import.counts.get(callsign="N0ZZZ")
    nobody = ev.log_import.counts.get(callsign="")
    page = c.get(url).content.decode()
    assert "N0ZZZ" in page and "5 QSOs" in page and ann.short_name in page
    # a name ending in an initial ("cap T.") is not followed by the sentence's full stop
    assert f"Uploaded by {cap.short_name} on {timezone.localdate():%b} " in page
    c.post(url, {"assign": "1", f"who-{stray.pk}": str(bo.pk), f"who-{nobody.pk}": "ignore"})
    stray.refresh_from_db()
    nobody.refresh_from_db()
    assert stray.user == bo and nobody.ignored
    bad = c.post(url, {"log": SimpleUploadedFile("x.csv", b"Callsign,Band\n")}, follow=True)
    assert "not an ADIF log" in bad.content.decode()


def test_a_member_leaves_the_board_from_their_profile():
    ann = _member("ann")
    c = Client()
    c.force_login(ann)
    c.post(reverse("leaderboard_listed"), {})
    ann.refresh_from_db()
    assert not ann.on_leaderboard
    c.post(reverse("leaderboard_listed"), {"on_leaderboard": "on"})
    ann.refresh_from_db()
    assert ann.on_leaderboard


def test_a_log_waits_for_the_events_dates():
    """With no start, a log would count in no academic year, so it is refused until there is one."""
    cap = _member("cap")
    ev = Event.objects.create(title="Field Day", state="draft")
    Captaincy.objects.create(event=ev, user=cap)
    c = Client()
    c.force_login(cap)
    page = c.post(
        reverse("event_log", args=[ev.pk]),
        {"log": SimpleUploadedFile("fd.adi", ADIF.encode())},
        follow=True,
    )
    assert "start and end first, then upload its log" in page.content.decode()
    assert not LogImport.objects.filter(event=ev).exists()
