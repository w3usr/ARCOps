"""What closing, canceling and removing do, whichever way it is asked for: who is told, what the
audit log holds, what is released and offered. One test per behavior, through each way in."""

from datetime import timedelta

import pytest
from django.test import Client
from django.utils import timezone

from apps.comms.models import Outbox
from apps.events.models import SignUp, Slot, Waitlist
from apps.events.services import waitlist
from apps.events.services.notify import confirm_token
from apps.ops.models import AuditLog

from .test_phase2 import _event, _user

pytestmark = pytest.mark.django_db


@pytest.fixture
def world():
    cap = _user("cap@example.org", "officer")
    mem = _user("mem@example.org")
    e, slots = _event(timezone.now() + timedelta(days=3), hours=3, captain=cap)
    c = Client()
    c.force_login(cap)
    return {"cap": cap, "mem": mem, "e": e, "slots": slots, "c": c}


def _toggle(w, slot, **post):
    return w["c"].post(f"/events/slot/{slot.pk}/toggle/", post)


def _bulk(w, action, slots, **post):
    return w["c"].post(
        f"/events/{w['e'].pk}/bulk/", {"action": action, "slots": [s.pk for s in slots], **post}
    )


def _audit(*actions):
    return list(
        AuditLog.objects.filter(action__in=actions).order_by("pk").values_list("action", flat=True)
    )


@pytest.mark.parametrize("how", ["one", "bulk"])
def test_closing_and_reopening_leave_the_people_in_and_tell_nobody(world, how):
    slot = world["slots"][0]
    su = SignUp.objects.create(slot=slot, user=world["mem"], role="operator")
    for action in ("close", "reopen"):
        if how == "one":
            _toggle(world, slot, what="close")
        else:
            _bulk(world, action, [slot])
        slot.refresh_from_db()
        assert slot.closed == (action == "close")
    assert SignUp.objects.filter(pk=su.pk).exists() and not Outbox.objects.exists()


def test_closing_in_bulk_writes_a_row_for_each_slot_as_closing_one_does(world):
    a, b, c = world["slots"]
    _bulk(world, "close", [a, b])
    _bulk(world, "reopen", [b, c])  # c was never closed: nothing changed there
    assert _audit("slot.close", "slot.reopen") == ["slot.close", "slot.close", "slot.reopen"]
    assert _audit("slots.close", "slots.reopen") == []
    assert [r.subject_id for r in AuditLog.objects.filter(action="slot.close").order_by("pk")] == [
        str(a.pk),
        str(b.pk),
    ]


@pytest.mark.parametrize("how", ["one", "bulk"])
def test_canceling_an_empty_slot_tells_nobody_and_leaves_one_audit_row(world, how):
    slot = world["slots"][0]
    if how == "one":
        _toggle(world, slot, what="cancel", confirmed="yes")
    else:
        _bulk(world, "cancel", [slot], confirmed="yes")
    slot.refresh_from_db()
    assert slot.cancelled and not Outbox.objects.exists()
    assert _audit("slot.cancelled") == ["slot.cancelled"]
    assert _audit("slots.cancel") == []


def test_canceling_a_slot_with_people_tells_each_with_the_reason_and_frees_them(world):
    slot = world["slots"][0]
    other = _user("two@example.org")
    for u in (world["mem"], other):
        SignUp.objects.create(slot=slot, user=u, role="observer")
    _toggle(world, slot, what="cancel", confirmed="yes", reason="Antenna down")
    slot.refresh_from_db()
    assert slot.cancelled and not slot.signups.exists()
    told = Outbox.objects.filter(body_html__contains="Antenna down")
    assert {o.user_id for o in told} == {world["mem"].pk, other.pk}
    assert _audit("signup.cancelled", "slot.cancelled") == ["signup.cancelled"] * 2 + [
        "slot.cancelled"
    ]


def test_bulk_cancel_leaves_a_slot_with_people_alone_and_tells_nobody(world):
    held, free = world["slots"][:2]
    SignUp.objects.create(slot=held, user=world["mem"], role="operator")
    _bulk(world, "cancel", [held, free], confirmed="yes")
    assert list(Slot.objects.filter(cancelled=True)) == [free]
    assert held.signups.count() == 1 and not Outbox.objects.exists()


def _remove_by(world, who, su):
    """The three ways a sign-up is removed; returns the audit `before` and who was told."""
    if who == "member":
        c = Client()
        c.force_login(world["mem"])
        c.post(f"/events/signup/{su.pk}/cancel/", {"confirmed": "yes"})
    elif who == "captain":
        world["c"].post(
            f"/events/signup/{su.pk}/cancel/", {"confirmed": "yes", "reason": "No show"}
        )
    else:
        Client().post(f"/events/cannot/{confirm_token(su, 'cannot')}/")


@pytest.mark.parametrize("who", ["member", "captain", "token"])
def test_removing_a_sign_up_audits_tells_and_offers_the_seat_on(world, who):
    slot = world["slots"][0]
    su = SignUp.objects.create(slot=slot, user=world["mem"], role="operator")
    waiting = _user("wait@example.org")
    waitlist.join(waiting, slot, "operator")

    _remove_by(world, who, su)

    assert not SignUp.objects.filter(pk=su.pk).exists()
    row = AuditLog.objects.get(action="signup.cancelled")
    expected = {"role": "operator", "user": world["mem"].pk}
    assert row.before == (expected | {"via": "token"} if who == "token" else expected)
    told = {o.user_id for o in Outbox.objects.exclude(user=waiting)}
    assert told == ({world["mem"].pk} if who == "captain" else {world["cap"].pk})
    assert Waitlist.objects.get(user=waiting).state == Waitlist.State.OFFERED
