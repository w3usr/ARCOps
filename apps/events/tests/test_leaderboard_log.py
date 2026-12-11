"""A captain's choices on an event's uploaded log (functional addendum A61): who made the QSOs of
a callsign matching no member, kept across saves and re-uploads."""

import datetime as dt

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.events.models import Captaincy, Event
from apps.events.services.leaderboard import academic_year, board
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


def _captain_with_log():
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
    c.post(url, {"log": SimpleUploadedFile("fd.adi", ADIF.encode())})
    return ev, c, url


def test_no_operator_credited_to_a_member_without_a_callsign_can_still_be_changed():
    bo = _member("bo")
    ev, c, url = _captain_with_log()
    nobody = ev.log_import.counts.get(callsign="")
    stray = ev.log_import.counts.get(callsign="N0ZZZ")
    c.post(url, {"assign": "1", f"who-{nobody.pk}": str(bo.pk), f"who-{stray.pk}": ""})
    assert f'name="who-{nobody.pk}"' in c.get(url).content.decode()
    c.post(url, {"assign": "1", f"who-{nobody.pk}": "ignore", f"who-{stray.pk}": ""})
    nobody.refresh_from_db()
    assert (nobody.user, nobody.ignored) == (None, True)


def test_a_callsign_set_aside_then_taken_by_a_member_counts_for_them_on_the_next_upload():
    ev, c, url = _captain_with_log()
    ev.log_import.counts.filter(callsign="N0ZZZ").update(ignored=True)
    zed = _member("zed", "N0ZZZ")
    row = import_log(ev, zed, ADIF.encode()).counts.get(callsign="N0ZZZ")
    assert (row.user, row.ignored) == (zed, False)
    assert [(u, n) for _r, u, n in board(academic_year(ev.start))["qsos"]] == [(zed, 1)]


def test_saving_keeps_a_credit_to_someone_since_archived():
    bo = _member("bo")
    ev, c, url = _captain_with_log()
    stray = ev.log_import.counts.get(callsign="N0ZZZ")
    nobody = ev.log_import.counts.get(callsign="")
    c.post(url, {"assign": "1", f"who-{stray.pk}": str(bo.pk), f"who-{nobody.pk}": ""})
    User.objects.filter(pk=bo.pk).update(archived_at=timezone.now())
    # the page still shows the credit, so the browser posts it back
    assert f'<option value="{bo.pk}" selected>' in c.get(url).content.decode()
    c.post(url, {"assign": "1", f"who-{stray.pk}": str(bo.pk), f"who-{nobody.pk}": "ignore"})
    stray.refresh_from_db()
    assert stray.user == bo


def test_a_form_from_before_a_re_upload_leaves_the_new_rows_alone():
    bo = _member("bo")
    ev, c, url = _captain_with_log()
    stale = ev.log_import.counts.get(callsign="N0ZZZ")
    c.post(url, {"assign": "1", f"who-{stale.pk}": str(bo.pk)})
    c.post(url, {"log": SimpleUploadedFile("fd.adi", ADIF.encode())})  # another captain
    c.post(url, {"assign": "1", f"who-{stale.pk}": ""})
    assert ev.log_import.counts.get(callsign="N0ZZZ").user == bo
