"""Who the leaderboard lists and which years it offers (A61), and that a deleted account leaves
nothing on it (FR-118)."""

import datetime as dt

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.services import delete_account
from apps.events.models import LogImport, OperatorCount
from apps.events.services.leaderboard import academic_year, board

from .test_leaderboard import _attend, _event, _member, _slot

pytestmark = pytest.mark.django_db


def test_the_board_opens_when_the_first_event_is_in_a_later_academic_year():
    ann = _member("ann", "N0AN")
    start = timezone.now() + dt.timedelta(days=400)  # next academic year at the earliest
    assert academic_year(start) > academic_year(timezone.now())
    _ev, pos = _event(start)
    _slot(pos, start)
    c = Client()
    c.force_login(ann)
    assert c.get(reverse("leaderboard")).status_code == 200


def test_the_board_lists_members_only():
    ann = _member("ann", "N0AN")
    sys = User.objects.create_user("sys@example.org", "x", first_name="sys", is_superuser=True)
    student = User.objects.create_user(
        "p@example.org", "x", groups=["provisional"], first_name="pat", callsign="K0PAT"
    )
    start = dt.datetime(2026, 10, 3, 14, tzinfo=dt.UTC)
    ev, pos = _event(start)
    for who in (ann, sys, student):
        _attend(_slot(pos, start), who)
    log = LogImport.objects.create(event=ev, uploaded_by=ann, qsos=5, dupes=0)
    OperatorCount.objects.create(log=log, callsign="N0AN", user=ann, qsos=2)
    OperatorCount.objects.create(log=log, callsign="K0PAT", user=student, qsos=3)
    now = board(2026)
    assert sorted(u.first_name for _r, u, _h in now["hours"]) == ["ann", "sys"]
    assert [u.first_name for _r, u, _n in now["qsos"]] == ["ann"]


def test_a_deleted_account_keeps_no_callsign_in_an_imported_log():
    sys = User.objects.create_user("sys@example.org", "x", first_name="sys", is_superuser=True)
    ann = _member("ann", "N0AN")
    ev, _pos = _event(dt.datetime(2026, 10, 3, 14, tzinfo=dt.UTC))
    log = LogImport.objects.create(event=ev, uploaded_by=sys, qsos=2, dupes=0)
    OperatorCount.objects.create(log=log, callsign="N0AN", user=ann, qsos=2)
    delete_account(sys, ann, "asked in writing")
    assert not log.counts.filter(callsign="N0AN").exists()
