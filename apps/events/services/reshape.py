"""Re-time, split or merge a slot that has people in it (FR-46).

Re-timed, the people stay, are told the old and the new time, and confirm again. Split, each
person is in both halves, since they signed up for the whole of it, and nobody is told. Merged,
which only back-to-back slots of one position can be, everyone from both is in the one slot.
Whatever the change, a reminder already sent is sent again, as its links name the slot's hours.
None of it once a slot has started or has a check-in or a no-show, so attendance stays true.
"""

from __future__ import annotations

from functools import partial

from django.db import transaction
from django.utils import timezone

from apps.comms.services import send
from apps.ops import when
from apps.ops.audit import record

from ..models import Event, ResponsibleAdult, RoleCapacity, SignUp, Slot, Waitlist
from .adults import name_guardians_on_slot
from .notify import slot_link, when_text
from .slots import SHORTEST, fits_on_air

WAITING = (Waitlist.State.PENDING, Waitlist.State.OFFERED)


def frozen(slot: Slot, now=None) -> str:
    """Why this slot's time can no longer change, as a sentence; "" when it can."""
    now = now or timezone.now()
    if slot.event.state in (Event.State.COMPLETED, Event.State.CANCELLED):
        return "The event is over, so this slot keeps its time."
    if slot.start <= now:
        return "This slot has started, so it keeps its time."
    if (
        slot.signups.exclude(checked_in_at=None).exists()
        or slot.signups.filter(no_show=True).exists()
    ):
        return "Someone has been checked in to this slot, so it keeps its time."
    return ""


def misfit(slot: Slot, start, end) -> str:
    """Why `slot` cannot run from `start` to `end`; "" when it can. Add a slot's two rules: an
    operating slot sits inside the on-air hours (A32: so not in a split contest's break), and a
    position has one slot at a time."""
    if end - start < SHORTEST:
        return "A slot is at least 15 minutes long."
    if slot.kind == "operating" and not fits_on_air(slot.event, start, end):
        return "An operating slot has to fit inside the on-air hours."
    clash = (
        Slot.objects.filter(position=slot.position, cancelled=False, start__lt=end, end__gt=start)
        .exclude(pk=slot.pk)
        .first()
    )
    if clash:
        return f"{slot.position} already has a slot at {when.local_span(clash.start, clash.end, year=True)}."
    return ""


def _tell(actor, signups, slot, was: str) -> int:
    """Their slot's time changed: the confirmation and the reminder were for the old one, so
    both start again, and each person is told the old time and the new."""
    for su in signups:
        su.confirmed_at = su.reminder_sent_at = None
        su.save(update_fields=["confirmed_at", "reminder_sent_at"])
        context = {
            "actor": actor.full_name,
            "event": slot.event,
            "was": was,
            "when": when_text(slot),
            "position": slot.position.name,
            "link": slot_link(slot),
        }
        # "cancellation" is the category a slot's other changes arrive in. Sent once the change
        # has committed, so a rolled-back change tells nobody and the mail holds no lock.
        transaction.on_commit(partial(send, "slot.changed", su.user, "cancellation", context))
    return len(signups)


@transaction.atomic
def retime(actor, slot: Slot, start, end) -> int:
    """Move `slot`; the caller has checked frozen() and misfit(). Returns how many were told."""
    was, before = when_text(slot), (slot.start, slot.end)
    slot.start, slot.end = start, end
    slot.save(update_fields=["start", "end"])
    told = _tell(actor, list(slot.signups.select_related("user")), slot, was)
    record(
        actor,
        "slot.retimed",
        slot,
        before={"start": before[0].isoformat(), "end": before[1].isoformat()},
        after={"start": start.isoformat(), "end": end.isoformat(), "people told": told},
    )
    return told


@transaction.atomic
def split(actor, slot: Slot, at) -> Slot:
    """Cut `slot` at `at`: it keeps the first part, and a new slot takes the second with the same
    seats, sign-up rules, people and waitlist. Nobody's hours change, so nobody is told."""
    second = Slot.objects.create(
        position=slot.position,
        start=at,
        end=slot.end,
        kind=slot.kind,
        closed=slot.closed,
        control_operator=slot.control_operator,
    )
    RoleCapacity.objects.bulk_create(
        RoleCapacity(slot=second, role=c.role, capacity=c.capacity) for c in slot.capacities.all()
    )
    for rule in slot.eligibility_rules.all():
        rule.pk, rule.slot = None, second
        rule.save()
    for su in slot.signups.all():
        adults = list(su.responsible_adults.all())
        copy = SignUp.objects.create(
            slot=second,
            user=su.user,
            role=su.role,
            note=su.note,
            note_at=su.note_at,
            confirmed_at=su.confirmed_at,
        )
        ResponsibleAdult.objects.bulk_create(
            ResponsibleAdult(
                signup=copy,
                name=a.name,
                email=a.email,
                phone=a.phone,
                member=a.member,
                automatic=a.automatic,
            )
            for a in adults
        )
    Waitlist.objects.bulk_create(
        Waitlist(slot=second, user=w.user, role=w.role)
        for w in slot.waitlist.filter(state__in=WAITING)
    )
    was_end, slot.end = slot.end, at
    slot.save(update_fields=["end"])
    # A reminder's links name the slot's hours, so each half is reminded again.
    slot.signups.update(reminder_sent_at=None)
    record(
        actor,
        "slot.split",
        slot,
        before={"end": was_end.isoformat()},
        after={
            "end": at.isoformat(),
            "second slot": second.pk,
            "people in both": slot.signups.count(),
        },
    )
    return second


@transaction.atomic
def merge(actor, first: Slot, second: Slot) -> int:
    """`second` follows straight on from `first`: `first` grows to its end and takes its people.
    Someone in both becomes one sign-up, in the role they held first. Each role keeps the larger
    seat count, raised to hold everyone (addendum A3). People whose hours grew are told and confirm
    again; someone who held both keeps a confirmation only if they had confirmed both. `second`
    is canceled, as a slot taken off the roster is. Returns how many were told."""
    was = {s.pk: when_text(s) for s in (first, second)}
    mine = {su.user_id: su for su in first.signups.all()}
    theirs = list(second.signups.select_related("user"))
    in_both = {su.user_id for su in theirs} & set(mine)
    grew = [(su, was[first.pk]) for uid, su in mine.items() if uid not in in_both]
    adults_kept = 0
    for su in theirs:
        held = mine.get(su.user_id)
        if held:  # in both: the hours they hold are the same as before
            if held.confirmed_at and not su.confirmed_at:
                held.confirmed_at = None
            # but the reminder's links name the slot's old hours: it is sent again
            held.reminder_sent_at = None
            held.save(update_fields=["confirmed_at", "reminder_sent_at"])
            # A minor's responsible adult named only on the later slot stays theirs (FR-64).
            named = {(a.member_id, a.name) for a in held.responsible_adults.all()}
            for a in su.responsible_adults.all():
                if (a.member_id, a.name) not in named:
                    a.signup = held
                    a.save(update_fields=["signup"])
                    adults_kept += 1
            su.delete()
        else:
            su.slot = first
            su.save(update_fields=["slot"])
            grew.append((su, was[second.pk]))
    for su in first.signups.all():  # a guardian and their ward may meet in the merged slot (A40)
        name_guardians_on_slot(actor, su)
    seats = {c.role: c.capacity for c in first.capacities.all()}
    for c in second.capacities.all():
        seats[c.role] = max(seats.get(c.role, 0), c.capacity)
    first.end = second.end
    first.closed = first.closed or second.closed  # closed if either was
    first.save(update_fields=["end", "closed"])
    # The later slot's own sign-up rules come with it where the earlier has none for that role;
    # where both have one, the earlier's stands, as the role held in the earlier slot does, and
    # the audit row names what was dropped (split already copies them).
    dropped = []
    for rule in second.eligibility_rules.all():
        if first.eligibility_rules.filter(role=rule.role).exists():
            dropped.append(rule.role)
        else:
            rule.pk, rule.slot = None, first
            rule.save()
    for role in set(seats) | set(first.signups.values_list("role", flat=True)):
        need = max(seats.get(role, 0), first.signups.filter(role=role).count())
        RoleCapacity.objects.update_or_create(slot=first, role=role, defaults={"capacity": need})
    here = set(first.signups.values_list("user_id", flat=True))
    # The waiting move with their own rows, so an offer keeps its state and the link in its
    # message still opens it. Someone now in the slot, or already waiting in the earlier
    # one, keeps one entry: an offer over a plain wait.
    for w in second.waitlist.filter(state__in=WAITING):
        dup = first.waitlist.filter(user_id=w.user_id, role=w.role).first()
        if w.user_id in here or (
            dup and (dup.state == Waitlist.State.OFFERED or w.state != Waitlist.State.OFFERED)
        ):
            w.delete()
            continue
        if dup:
            dup.delete()
        w.slot = first
        w.save(update_fields=["slot"])
    second.waitlist.all().delete()
    second.cancelled = True
    second.save(update_fields=["cancelled"])
    from . import waitlist

    for role in seats:  # the merged slot may have seats free: offer them (FR-57)
        transaction.on_commit(partial(waitlist.on_place_opened, first, role))
    told = sum(_tell(actor, [su], first, old) for su, old in grew)
    record(
        actor,
        "slot.merged",
        first,
        before={"end": second.start.isoformat(), "merged slot": second.pk},
        after={
            "end": first.end.isoformat(),
            "people": len(here),
            "people told": told,
            "rules dropped": dropped,
            "in both": len(in_both),
            "adults kept from the later slot": adults_kept,
        },
    )
    return told
