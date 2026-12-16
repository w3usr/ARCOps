"""Two requests at the same moment, each on its own database connection, as on PostgreSQL with
more than one web process. SQLite needs no such test: its IMMEDIATE transactions let one writer
in at a time, and the in-memory test database is one connection.

Seat-taking (FR-57) holds the slot's row lock across the count and the write; the sign-in limit
(FR-99) rests on the shared cache's `add` letting exactly one caller take a lock.
"""

import threading
from datetime import timedelta

import pytest
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.core.management import call_command
from django.db import connection
from django.test import override_settings
from django.utils import timezone

from apps.accounts.models import User
from apps.events.models import Event, Location, Position, RoleCapacity, SignUp, Slot, Waitlist
from apps.events.services import waitlist
from config.settings import base

pytestmark = [
    # Each thread must see what the others committed. No serialized_rollback: reloading the saved
    # database collides with the content types the emptying after any other transactional test
    # (the migration tests) puts back, so these tests make the one group they need themselves.
    pytest.mark.django_db(transaction=True),
    pytest.mark.skipif(connection.vendor == "sqlite", reason="one writer at a time on SQLite"),
]


def _at_once(*calls):
    """Each call in a thread of its own, so on a connection of its own; their results, or the
    first exception one raised."""
    results, errors = [None] * len(calls), []

    def run(i, call):
        try:
            results[i] = call()
        except Exception as exc:  # noqa: BLE001
            errors.append(exc)
        finally:
            connection.close()  # the thread's own; the test database cannot be dropped while open

    threads = [threading.Thread(target=run, args=(i, c)) for i, c in enumerate(calls)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    if errors:
        raise errors[0]
    return results


@pytest.fixture
def count_together(monkeypatch):
    """Hold each caller at the seat count until both arrive, or two seconds pass. Without the
    slot's lock both count the same free seat; with it, the second waits at the lock instead."""
    barrier, real = threading.Barrier(2, timeout=2), waitlist.seats_open

    def held(*args, **kwargs):
        try:
            barrier.wait()
        except threading.BrokenBarrierError:
            pass
        return real(*args, **kwargs)

    monkeypatch.setattr(waitlist, "seats_open", held)


@pytest.fixture
def slot():
    """A published event's slot, one seat per role, three days out."""
    start = timezone.now() + timedelta(days=3)
    event = Event.objects.create(title="Sprint", state=Event.State.PUBLISHED)
    event.start, event.end = start, start + timedelta(hours=1)
    event.save(update_fields=["start", "end"])
    position = Position.objects.create(
        location=Location.objects.create(event=event, name="Club station"), name="Run"
    )
    s = Slot.objects.create(position=position, start=start, end=start + timedelta(hours=1))
    RoleCapacity.objects.create(slot=s, role="observer", capacity=1)
    return s


def _member(email):
    Group.objects.get_or_create(name="member")  # the emptying took the migrations' groups away
    return User.objects.create_user(email, "pw-Testing-123", groups=["member"], first_name="M")


def _sign_up(slot, user):
    return lambda: waitlist.take_seat(
        slot,
        "observer",
        lambda: SignUp.objects.create(slot=slot, user=user, role="observer"),
        user,
    )


def test_two_requests_for_the_last_seat_do_not_both_take_it(slot, count_together):
    a, b = _member("a@example.org"), _member("b@example.org")
    taken = _at_once(_sign_up(slot, a), _sign_up(slot, b))
    assert sum(t is not None for t in taken) == 1
    assert SignUp.objects.filter(slot=slot).count() == 1


def test_a_freed_seat_goes_to_the_line_or_to_a_sign_up_not_to_both(slot, count_together):
    """An open offer holds its seat, so the offer and a direct sign-up racing for one seat
    cannot both succeed."""
    waiting, direct = _member("w@example.org"), _member("d@example.org")
    Waitlist.objects.create(slot=slot, user=waiting, role="observer")
    _at_once(lambda: waitlist.offer_next(slot, "observer"), _sign_up(slot, direct))
    offers = Waitlist.objects.filter(slot=slot, state=Waitlist.State.OFFERED).count()
    assert offers + SignUp.objects.filter(slot=slot).count() == 1


@override_settings(CACHES=base.CACHES)
def test_the_shared_cache_lets_exactly_one_caller_take_a_lock():
    """allauth's sign-in limit takes its lock with cache.add; eight callers at once, each round
    on a fresh key, and one of them gets it."""
    call_command("createcachetable", verbosity=0)
    callers = 8
    try:
        for round_ in range(10):
            barrier = threading.Barrier(callers, timeout=5)

            def take(key=f"sign-in:{round_}:lock", barrier=barrier):
                barrier.wait()
                return cache.add(key, True, timeout=10)

            assert sum(_at_once(*[take] * callers)) == 1
    finally:
        cache.clear()
