"""A submit made twice must not do its work twice.

Each test stands the second request in for the double click: it lets another request finish
between this request's check and its write, which is what two simultaneous submits do.
"""

from datetime import timedelta

import pytest
from django.test import Client
from django.utils import timezone

from apps.comms.models import Outbox
from apps.events import views, views_slots
from apps.events.models import SignUp
from apps.ops.models import AuditLog

from .test_phase2 import _event, _user

pytestmark = pytest.mark.django_db


def _client(user):
    c = Client()
    c.force_login(user)
    return c


def _run_once_before(monkeypatch, module, name, other_request):
    """`module.name` runs `other_request()` the first time it is called, then does its own work."""
    real, ran = getattr(module, name), []

    def wrapper(*args, **kwargs):
        if not ran:
            ran.append(True)
            other_request()
        return real(*args, **kwargs)

    monkeypatch.setattr(module, name, wrapper)


def test_bulk_sign_up_beaten_to_a_slot_is_told_so_not_a_server_error(monkeypatch):
    cap = _user("cap@example.org", "officer")
    mem = _user("mem@example.org")
    e, slots = _event(timezone.now() + timedelta(days=3), captain=cap)
    c = _client(mem)
    post = {"action": "signup", "role": "operator", "slots": [slots[0].pk]}
    _run_once_before(
        monkeypatch,
        views_slots,
        "can_sign_up",
        lambda: SignUp.objects.create(slot=slots[0], user=mem, role="observer"),
    )

    r = c.post(f"/events/{e.pk}/bulk/", post, follow=True)

    assert r.status_code == 200
    assert SignUp.objects.filter(slot=slots[0], user=mem).count() == 1
    assert "you already hold it" in r.content.decode()


@pytest.mark.parametrize("who", ["member", "token"])
def test_a_cancel_made_twice_tells_the_captains_once(monkeypatch, who):
    cap = _user("cap@example.org", "officer")
    mem = _user("mem@example.org")
    e, slots = _event(timezone.now() + timedelta(days=3), captain=cap)
    su = SignUp.objects.create(slot=slots[0], user=mem, role="operator")
    if who == "member":
        url, post = f"/events/signup/{su.pk}/cancel/", {"confirmed": "yes"}
    else:
        from apps.events.services.notify import confirm_token

        url, post = f"/events/cannot/{confirm_token(su, 'cannot')}/", {}
    _run_once_before(monkeypatch, views, "would_break", lambda: _client(mem).post(url, post))

    _client(mem).post(url, post)

    assert not SignUp.objects.filter(pk=su.pk).exists()
    assert Outbox.objects.filter(user=cap).count() == 1
    assert AuditLog.objects.filter(action="signup.cancelled").count() == 1
