"""FR-57: waitlists. A member joins the list for a full role; when a place opens, the first
pending entry is offered it by message and has a window to accept before it passes on."""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable
from datetime import datetime, timedelta

from django.conf import settings as dj
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from apps.comms.services import send
from apps.ops.audit import record
from apps.ops.config import setting
from apps.ops.templatetags.labels import role_label

from ..models import Event, RoleCapacity, SignUp, Slot, Waitlist
from .adults import name_guardians_on_slot


def offer_hours() -> int:
    return int(setting("defaults.waitlist_offer_hours", 12))


def seats_open(slot: Slot, role: str, user=None) -> bool:
    """A place in `role` that can be taken now: the slot is live and not over, its event
    published or locked, and the role has a seat free. Offering and accepting both ask this, so an
    offer on a slot or an event canceled since cannot be made or taken. A slot a captain has
    closed takes nobody either, as joining its waitlist is refused, and nor does one that has
    ended: it could never be attended, and would count as scheduled in the participation report.

    An offer out to somebody else holds its seat (FR-57), so a direct sign-up cannot jump the
    line; `user` is the person taking it, whose own offer does not count."""
    now = timezone.now()
    if slot.cancelled or slot.closed or slot.end <= now:
        return False
    if slot.event.state not in (Event.State.PUBLISHED, Event.State.LOCKED):
        return False
    cap = RoleCapacity.objects.filter(slot=slot, role=role).first()
    if not cap:
        return False
    offered = offers_out([slot], user)[(slot.pk, role)]
    return slot.signups.filter(role=role).count() + offered < cap.capacity


def offers_out(slots, but=None) -> Counter[tuple[int, str]]:
    """The seats held by offers out, by (slot id, role), for sign-up and every page that shows a
    seat free to agree. An offer holds its seat whatever its window says until it is taken,
    withdrawn or passed on, so nobody signs up between its lapsing and the next in line being
    offered it. `but` is the person whose own offer does not count."""
    offers = Waitlist.objects.filter(slot__in=slots, state=Waitlist.State.OFFERED)
    if but is not None:
        offers = offers.exclude(user=but)
    return Counter(offers.values_list("slot_id", "role"))


def take_seat[T](slot: Slot, role: str, make: Callable[[], T], user=None) -> T | None:
    """`make()` if a seat in `role` is open, else None, the check and the write in one transaction.
    Every path that fills a seat goes through here, so two requests for the last seat cannot both
    pass the count: SQLite's IMMEDIATE mode takes the write lock first, and on Postgres the slot's
    row lock does (SQLite ignores `select_for_update`)."""
    with transaction.atomic():
        Slot.objects.select_for_update().get(pk=slot.pk)
        return make() if seats_open(slot, role, user) else None


def join(user, slot: Slot, role: str) -> Waitlist:
    entry, _ = Waitlist.objects.get_or_create(
        slot=slot, user=user, role=role, defaults={"state": Waitlist.State.PENDING}
    )
    # Any finished entry goes back in line, at the back: withdrawn, lapsed, or accepted for a
    # place since given up. The line runs by `created`, so it is the time of this join.
    if entry.state not in (Waitlist.State.PENDING, Waitlist.State.OFFERED):
        entry.state, entry.created = Waitlist.State.PENDING, timezone.now()
        entry.save(update_fields=["state", "created"])
    record(user, "waitlist.joined", entry, after={"role": role})
    return entry


def withdraw(user, entry: Waitlist) -> None:
    held_an_offer = entry.state == Waitlist.State.OFFERED
    entry.state = Waitlist.State.WITHDRAWN
    entry.save(update_fields=["state"])
    record(user, "waitlist.withdrawn", entry)
    if held_an_offer:  # the seat it held goes to the next in line
        offer_next(entry.slot, entry.role)


def offer_next(slot: Slot, role: str, now: datetime | None = None) -> Waitlist | None:
    """Called when a place in `role` opens. Offers it to the first pending entry."""
    now = now or timezone.now()
    expires = now + timedelta(hours=offer_hours())
    # The count and the offer under the slot's lock, as take_seat holds it: an open offer counts
    # as a taken seat, so each freed seat is offered once, and a second freed with the first goes
    # to the next in line rather than to whoever signs up directly. On SQLite the write lock does
    # it; on Postgres the row lock (SQLite ignores `select_for_update`).
    with transaction.atomic():
        Slot.objects.select_for_update().get(pk=slot.pk)
        if not seats_open(slot, role):
            return None
        # The first in line who can still use it: an account without access is passed over.
        entry = next(
            (
                e
                for e in Waitlist.objects.filter(slot=slot, role=role, state=Waitlist.State.PENDING)
                .exclude(user__in=slot.signups.values("user"))  # already in the slot, another role
                .select_related("user")
                if e.user.has_access
            ),
            None,
        )
        if entry is None:
            return None
        if not Waitlist.objects.filter(pk=entry.pk, state=Waitlist.State.PENDING).update(
            state=Waitlist.State.OFFERED, offered_at=now, offer_expires_at=expires
        ):
            return None  # taken off the list or offered meanwhile
    entry.state, entry.offered_at, entry.offer_expires_at = Waitlist.State.OFFERED, now, expires
    from .notify import when_text

    site = dj.SITE_URL
    send(
        "waitlist.offer",
        entry.user,
        "moved",
        {
            "event": slot.event,
            "when": when_text(slot),
            "position": slot.position.name,
            "role": role_label(role),
            "expires": entry.offer_expires_at,
            "link": site + reverse("waitlist_accept", args=[entry.pk]),
        },
    )
    return entry


def accept(user, entry: Waitlist) -> SignUp | None:
    from .eligibility import can_sign_up

    if entry.user_id != user.pk or entry.state != Waitlist.State.OFFERED:
        return None
    if entry.offer_expires_at and entry.offer_expires_at < timezone.now():
        return None
    if not seats_open(entry.slot, entry.role, user):
        return None
    holds = entry.slot.signups.filter(user=user).exists()
    if holds or not can_sign_up(user, entry.slot, entry.role)[0]:
        # Already in the slot in another role, or no longer eligible: the offer passes
        # on rather than being marked taken while the seat stays empty.
        entry.state = Waitlist.State.WITHDRAWN
        entry.save(update_fields=["state"])
        record(user, "waitlist.withdrawn", entry, after={"by": "not taken up at acceptance"})
        offer_next(entry.slot, entry.role)
        return None
    su = take_seat(
        entry.slot,
        entry.role,
        lambda: SignUp.objects.create(slot=entry.slot, user=user, role=entry.role, note=""),
        user,
    )
    if su is None:
        return None
    entry.state = Waitlist.State.ACCEPTED
    entry.save(update_fields=["state"])
    record(user, "signup.created", su, after={"role": entry.role, "waitlist": entry.pk})
    name_guardians_on_slot(user, su)
    offer_next(entry.slot, entry.role)  # a second seat freed with this one goes to the next
    return su


def expire_offers(now: datetime | None = None) -> int:
    """Offers past their window lapse and the place is offered to the next in line."""
    now = now or timezone.now()
    lapsed = list(
        Waitlist.objects.filter(
            state=Waitlist.State.OFFERED, offer_expires_at__lt=now
        ).select_related("slot")
    )
    n = 0
    for e in lapsed:
        # Claimed as in offer_next: a second run holding the same list lapses nothing twice.
        if not Waitlist.objects.filter(pk=e.pk, state=Waitlist.State.OFFERED).update(
            state=Waitlist.State.EXPIRED
        ):
            continue
        n += 1
        offer_next(e.slot, e.role, now)
    return n


def on_place_opened(slot: Slot, role: str) -> None:
    """Hook for the paths that open places: a cancellation, a removal, seats added, a merge.
    Several places can open at once, so each goes to the next in line."""
    try:
        while offer_next(slot, role):
            pass
    except Exception:  # noqa: BLE001 - a waitlist hiccup must not break a cancellation
        import logging

        logging.getLogger(__name__).exception("waitlist offer failed")


def access_removed(actor, user) -> None:
    """FR-118, FR-57: an account losing access leaves every waitlist,
    and an offer it held passes on to the next in line."""
    now = timezone.now()
    for entry in Waitlist.objects.filter(
        user=user,
        state__in=[Waitlist.State.PENDING, Waitlist.State.OFFERED],
        slot__end__gte=now,
    ).select_related("slot"):
        offered = entry.state == Waitlist.State.OFFERED
        entry.state = Waitlist.State.WITHDRAWN
        entry.save(update_fields=["state"])
        record(actor, "waitlist.withdrawn", entry, after={"by": "access removed"})
        if offered:
            offer_next(entry.slot, entry.role, now)
