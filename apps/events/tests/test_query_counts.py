"""The events pages read a fixed number of queries however much there is to show.

Each query is a round trip on a database server; a page that asks again for every row grows
with the club. Each test reads a page at two sizes and expects the same count.
"""

from datetime import timedelta

import pytest
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from apps.events.models import Event, Location, Position, SignUp
from apps.events.services.slots import generate_slots

pytestmark = pytest.mark.django_db


def _event(officer, hours, title="Contest", days=7):
    """A published event `days` from now with one position and `hours` hour-long slots."""
    ev = Event.objects.create(title=title, state=Event.State.PUBLISHED, created_by=officer)
    start = (timezone.now() + timedelta(days=days)).replace(minute=0, second=0, microsecond=0)
    Event.objects.filter(pk=ev.pk).update(start=start, end=start + timedelta(hours=hours))
    ev.refresh_from_db()
    pos = Position.objects.create(location=Location.objects.create(event=ev, name="S"), name="Run")
    return ev, generate_slots(ev, [pos], minutes=60)


def _count(user, url):
    c = Client()
    c.force_login(user)
    c.get(url)  # warm caches (content types)
    with CaptureQueriesContext(connection) as q:
        assert c.get(url).status_code == 200
    return len(q)


def test_a_members_schedule_reads_the_same_queries_however_many_sign_ups(officer, member):
    counts = {}
    for n in (5, 20):
        SignUp.objects.filter(user=member).delete()
        _, slots = _event(officer, n, title=f"Contest {n}")
        for slot in slots:
            SignUp.objects.create(slot=slot, user=member, role="operator")
        counts[n] = _count(member, "/events/mine/")
    assert counts[20] == counts[5], counts


def test_a_members_events_list_reads_the_same_queries_however_many_events(officer, member):
    counts = {}
    for n in (5, 20):
        while Event.objects.count() < n:
            _event(officer, 2, title=f"Contest {Event.objects.count()}")
        counts[n] = _count(member, "/events/")
    assert counts[20] == counts[5], counts


def test_a_participation_report_reads_the_same_queries_however_many_people(officer):
    from apps.accounts.models import User

    counts = {}
    for n in (5, 20):
        ev, slots = _event(officer, n, title=f"Contest {n}", days=-2)
        for i, slot in enumerate(slots):
            u = User.objects.create_user(
                f"p{n}-{i}@example.org", "pw-Testing-123", groups=["member"]
            )
            SignUp.objects.create(slot=slot, user=u, role="operator", checked_in_at=slot.start)
        counts[n] = _count(officer, f"/events/{ev.pk}/participation/")
    assert counts[20] == counts[5], counts


def test_the_slot_generator_reads_the_same_queries_however_many_positions(officer):
    """Once slots exist the generator fills the empty hours, which reads every position's slots:
    in one query, not one per position, on the page and in the preview beside its fields."""
    form = {"minutes": "60", "setup_slots": "0", "breakdown_slots": "0"}
    form |= {"cap_operator": "1", "cap_mentor": "0"}
    c = Client()
    c.force_login(officer)
    counts = {}
    for n in (1, 5):
        ev, _ = _event(officer, 3, title=f"Contest {n}")
        loc = ev.locations.get()
        for i in range(1, n):
            generate_slots(ev, [Position.objects.create(location=loc, name=f"P{i}")], minutes=60)
        counts[n] = []
        for method, url, data in (
            (c.get, f"/events/{ev.pk}/slots/generate/", None),
            (c.post, f"/events/{ev.pk}/slots/preview/", form),
        ):
            method(url, data)  # warm caches (content types)
            with CaptureQueriesContext(connection) as q:
                r = method(url, data)
            assert r.status_code == 200
            counts[n].append(len(q))
        assert b"nothing would be added" in r.content  # the preview filled, not refused the form
    assert counts[5] == counts[1], counts


def test_an_officers_events_list_reads_the_same_queries_however_many_events(officer):
    counts = {}
    for n in (5, 20):
        while Event.objects.count() < n:
            _event(officer, 2, title=f"Contest {Event.objects.count()}")
        counts[n] = _count(officer, "/events/")
    assert counts[20] == counts[5], counts
