"""An event's uploaded log reviewed by its captain (functional addendum A61): a callsign held by
two accounts, an operator typed longer than any callsign, and the audit record of a credit."""

import datetime as dt

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.events.models import Captaincy, Event
from apps.events.services.qso_log import import_log

pytestmark = pytest.mark.django_db

# A made-up log: invented callsigns only, one QSO each for N0ZZZ and for no operator.
ADIF = """<EOH>
<CALL:5>K0CCC <BAND:3>40m <MODE:2>CW <OPERATOR:5>N0ZZZ <EOR>
<CALL:5>K0DDD <BAND:3>40m <MODE:2>CW <EOR>
"""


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


def _captain_with_log(adif=ADIF):
    """An event with its log uploaded, and a client signed in as its captain."""
    cap = _member("cap")
    start = timezone.now() - dt.timedelta(days=1)
    ev = Event.objects.create(
        title="Field Day", state="completed", start=start, end=start + dt.timedelta(days=1)
    )
    Captaincy.objects.create(event=ev, user=cap)
    c = Client()
    c.force_login(cap)
    url = reverse("event_log", args=[ev.pk])
    c.post(url, {"log": SimpleUploadedFile("fd.adi", adif.encode())})
    return ev, c, url


def test_a_callsign_held_by_two_accounts_is_left_for_the_captain_to_credit():
    _member("amy", "N0ZZZ")
    _member("zoe", "N0ZZZ", archived_at=timezone.now())  # last in name order
    ev, c, url = _captain_with_log()
    row = ev.log_import.counts.get(callsign="N0ZZZ")
    assert row.user is None
    assert f'name="who-{row.pk}"' in c.get(url).content.decode()


def test_a_shared_callsign_credited_by_the_captain_can_still_be_changed():
    amy = _member("amy", "N0ZZZ")
    _member("zoe", "N0ZZZ", archived_at=timezone.now())
    ev, c, url = _captain_with_log()
    row = ev.log_import.counts.get(callsign="N0ZZZ")
    nobody = ev.log_import.counts.get(callsign="")
    c.post(url, {"assign": "1", f"who-{row.pk}": str(amy.pk), f"who-{nobody.pk}": ""})
    row.refresh_from_db()
    assert row.user == amy
    assert f'name="who-{row.pk}"' in c.get(url).content.decode()


def test_an_operator_typed_longer_than_a_callsign_is_kept_to_what_the_column_holds():
    ev, _c, _url = _captain_with_log()
    long_op = "<EOH><CALL:5>K0CCC <BAND:3>40m <MODE:2>CW <OPERATOR:22>JOHN DOE (NIGHT SHIFT)<EOR>"
    row = import_log(ev, None, long_op.encode()).counts.get()
    row.full_clean()  # what Postgres enforces and SQLite does not
    assert (row.callsign, row.user, row.qsos) == ("JOHN DOE (NIGHT SHIF", None, 1)


def test_crediting_a_row_is_recorded_and_leaving_one_as_it_was_is_not():
    from apps.ops.models import AuditLog

    bo = _member("bo")
    ev, c, url = _captain_with_log()
    stray = ev.log_import.counts.get(callsign="N0ZZZ")
    nobody = ev.log_import.counts.get(callsign="")
    c.post(url, {"assign": "1", f"who-{stray.pk}": str(bo.pk), f"who-{nobody.pk}": ""})
    entries = AuditLog.objects.filter(action="event.log_credit")
    assert [(e.subject_type, e.subject_id, e.before, e.after) for e in entries] == [
        (
            "OperatorCount",
            str(stray.pk),
            {"user": None, "ignored": False},
            {"user": bo.pk, "ignored": False},
        )
    ]
