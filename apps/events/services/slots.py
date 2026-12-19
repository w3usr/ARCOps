"""Slot generation (FR-46 to FR-48) and event health (FR-66)."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, time, timedelta

from django.template.defaultfilters import pluralize
from django.utils import timezone

from apps.ops.audit import record
from apps.ops.config import read_once

from ..models import OnAirRange, SignUp, Slot
from .viability import evaluate, held_for


def generate_slots(
    event,
    positions,
    minutes: int = 60,
    setup_slots: int = 0,
    breakdown_slots: int = 0,
    windows=None,
    setup_minutes: int | None = None,
    breakdown_minutes: int | None = None,
    fill: bool = False,
):
    """Fill each stretch of on-air hours with slots of `minutes`, aligned to its start, with a
    final short slot if its length is not a multiple. `windows`, when given, is a list of
    (start, end) datetimes to fill; otherwise the event's on-air hours, which are its whole
    start and end unless the club has chosen otherwise.
    Setup slots go before the first stretch and breakdown slots after the last (FR-47).
    With `fill` (FR-48), only the hours no slot has yet, and no setup or breakdown: every
    existing slot, its seats and its sign-ups stay as they are, so this runs after people have
    signed up. Setup and breakdown are left to Add a slot."""
    return [
        Slot.objects.create(position=pos, start=a, end=b, kind=kind)
        for pos, a, b, kind in plan_slots(
            event,
            positions,
            minutes,
            setup_slots,
            breakdown_slots,
            windows,
            fill=fill,
            setup_minutes=setup_minutes,
            breakdown_minutes=breakdown_minutes,
        )
    ]


def plan_slots(
    event,
    positions,
    minutes=60,
    setup_slots=0,
    breakdown_slots=0,
    windows=None,
    fill=False,
    setup_minutes=None,
    breakdown_minutes=None,
):
    """(position, start, end, kind) for each slot the generator would make, without making any:
    what generating and filling create, and what the preview counts, from one place.
    With `fill`, only the hours no slot covers, and no setup or breakdown. Setup and
    breakdown slots are of their own length (FR-47), an operating slot's when none is given."""
    step = timedelta(minutes=minutes)
    before = timedelta(minutes=setup_minutes or minutes)
    after = timedelta(minutes=breakdown_minutes or minutes)
    spans = windows or on_air(event)
    taken = defaultdict(list)  # every position's slot times in one query, not one per position
    if fill:
        rows = Slot.objects.filter(position__in=positions).values_list("position", "start", "end")
        for pos_id, a, b in rows:
            taken[pos_id].append((a, b))
    for pos in positions:
        for start, end in empty_hours(taken[pos.pk], spans) if fill else spans:
            for a, b in _cut(start, end, step):
                yield pos, a, b, "operating"
        if fill or not spans:
            continue
        first, last = min(s for s, _ in spans), max(e for _, e in spans)
        for i in range(setup_slots):
            yield pos, first - before * (i + 1), first - before * i, "setup"
        for i in range(breakdown_slots):
            yield pos, last + after * i, last + after * (i + 1), "breakdown"


# The generator's line when filling would add nothing; the dialog shows it in place of the button.
NOTHING_TO_ADD = "Every hour already has a slot; nothing would be added."


def describe(event, positions, minutes=60, setup_slots=0, breakdown_slots=0, fill=False) -> str:
    """The line the generator shows before anything is made: how many slots, per position
    and across positions; or, filling, how many go into the empty hours. ponytail: per position
    as the first position has it, which is every position's count when generating."""
    planned = list(plan_slots(event, positions, minutes, setup_slots, breakdown_slots, fill=fill))
    n = len(planned)
    if fill:
        if not n:
            return NOTHING_TO_ADD
        return f"Adds {n} slot{pluralize(n)} to the empty hours."
    positions = list(positions)
    each = sum(1 for p, *_ in planned if p == positions[0]) if positions else 0
    kinds = [
        f"a {kind}" if count == 1 else f"{count} {kind}"
        for kind, count in (("setup", setup_slots), ("breakdown", breakdown_slots))
        if count
    ]
    many = pluralize(max(setup_slots, breakdown_slots))
    tail = f", including {' and '.join(kinds)} slot{many} each" if kinds else ""
    return (
        f"{n} slot{pluralize(n)}: {each} per position × {len(positions)} "
        f"position{pluralize(len(positions))}{tail}."
    )


def _cut(start, end, step):
    """Consecutive (start, end) pieces of `step`, the last one short if it does not divide."""
    t = start
    while t < end:
        yield t, min(t + step, end)
        t = min(t + step, end)


SHORTEST = timedelta(minutes=15)  # the generator form's minimum slot length


def empty_hours(taken, spans) -> list[tuple]:
    """The parts of `spans` that none of one position's slots, `taken` as (start, end), covers.
    A canceled slot still covers its time: a cancellation is a decision a bulk fill should not
    undo. Pieces shorter than SHORTEST are left out, so a grid of other lengths does not leave
    slivers."""
    taken = sorted(taken)
    out = []
    for start, end in spans:
        t = start
        for a, b in taken:
            if b <= t or a >= end:
                continue
            if a - t >= SHORTEST:
                out.append((t, a))
            t = max(t, b)
        if end - t >= SHORTEST:
            out.append((t, end))
    return out


# ------------------------------------------------------------- on-air hours (A15) ---

HOUR = timedelta(hours=1)


def merge(spans) -> list[tuple]:
    """Sorted, with overlapping and touching spans joined."""
    out: list[list] = []
    for a, b in sorted(spans):
        if a >= b:
            continue
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [tuple(x) for x in out]


def clip(spans, bounds) -> list[tuple]:
    """The parts of `spans` inside `bounds`, merged."""
    return merge(
        (max(a, c), min(b, d)) for a, b in spans for c, d in bounds if max(a, c) < min(b, d)
    )


def span_of(event) -> list[tuple]:
    """The event's start and end as a list of one span, or [] until both are set (A32)."""
    return [(event.start, event.end)] if event.start and event.end else []


def left_outside(event, start, end) -> list:
    """The live operating slots a start and end of `start` to `end` would leave outside the event:
    an operating slot fits inside it (FR-38, A32), so these go if it changes. Setup and breakdown
    sit outside it by design (FR-47) and stay."""
    live = Slot.objects.filter(position__location__event=event, kind="operating", cancelled=False)
    return [s for s in live if not (start <= s.start and s.end <= end)]


def chosen(event) -> list[tuple]:
    """The club's own stretches, clipped to the event's start and end; [] when it has chosen
    none."""
    return clip([(r.start, r.end) for r in event.on_air_ranges.all()], span_of(event))


def on_air(event) -> list[tuple]:
    """When the club means to be on the air: its chosen stretches, or the event's whole span when
    it has chosen none. A split contest's break is the time between two stretches (A32)."""
    return chosen(event) or span_of(event)


def fits_on_air(event, start, end) -> bool:
    """An operating slot has to fit inside the on-air hours (A32)."""
    return any(a <= start and end <= b for a, b in on_air(event))


def set_on_air(event, spans) -> list[tuple]:
    """Store `spans` as the event's on-air hours, clipped and merged. Stretches that come to the
    whole span are stored as nothing, which means the same and follows the span if it changes.
    Slots are never touched."""
    span = span_of(event)
    spans = clip(spans, span)
    OnAirRange.objects.filter(event=event).delete()
    if spans and spans != span:
        OnAirRange.objects.bulk_create(OnAirRange(event=event, start=a, end=b) for a, b in spans)
    return spans if spans != span else []


@read_once
def health(event) -> dict:
    """FR-66: counts by status, hours against limits, and the sign-ups in the next 48 hours that
    are neither confirmed nor checked in. A closed slot counts as closed, as the event page's
    coverage counts it, whoever is in it."""
    counts = {"total": 0, "empty": 0, "not_viable": 0, "viable": 0, "closed": 0}
    slots = list(
        Slot.objects.filter(position__location__event=event, cancelled=False)
        .select_related("position__location__event")
        .prefetch_related("signups__user__license", "signups__responsible_adults")
    )
    held = held_for(slots)
    for slot in slots:
        counts["total"] += 1
        if slot.closed:
            counts["closed"] += 1
        else:
            counts[evaluate(slot, list(slot.signups.all()), held).status] += 1
    report = limit_report(event)
    now = timezone.now()
    unconfirmed = SignUp.objects.filter(
        slot__position__location__event=event,
        slot__cancelled=False,
        slot__start__gte=now,
        slot__start__lte=now + timedelta(hours=48),
        confirmed_at__isnull=True,
        checked_in_at__isnull=True,
    ).count()
    return {
        "counts": counts,
        "unconfirmed_48h": unconfirmed,
        "scheduled_hours": report["total"],
        "over_total_limit": report["over_total"],
        "limits": report,
    }


# ------------------------------------------------------------- operating limits (FR-39) ---


def _basis_zone(event):
    from .roster import UTC, display_zone

    limit = getattr(event, "limit", None)
    return display_zone(event) if (limit and limit.day_basis == "local") else UTC


def limit_report(event) -> dict:
    """FR-39, FR-62: operating hours per day against the per-day limit and in total against the
    total limit; the slots that push a day or the event over are named. Advisory only.

    On-air time is the station's: the clock time covered by any operating slot, so positions on
    the air at once count once, and a gap shorter than the minimum break is not off time. It is
    merged once for the whole event, then cut at midnight in the day basis's zone, so a slot that
    crosses midnight counts on each day it covers."""
    limit = getattr(event, "limit", None)
    zone = _basis_zone(event)
    per_day: dict[str, float] = {}
    over_ids: set[int] = set()
    total = 0.0
    day_max = float(limit.max_hours_per_day) if (limit and limit.max_hours_per_day) else None
    total_max = float(limit.max_total_hours) if (limit and limit.max_total_hours) else None
    min_break = timedelta(minutes=(limit.min_break_minutes or 0) if limit else 0)

    def by_day(a, b):
        """(day, hours) for each part of a to b, cut at midnight in `zone`."""
        while a < b:
            local = a.astimezone(zone)
            midnight = datetime.combine(local.date() + timedelta(days=1), time(), tzinfo=zone)
            cut = min(b, midnight)
            yield local.strftime("%Y-%m-%d"), (cut - a).total_seconds() / 3600
            a = cut

    edge = None  # the end of the on-air time so far
    for s in Slot.objects.filter(
        position__location__event=event, kind="operating", cancelled=False
    ).order_by("start", "position_id"):
        # Only the time not yet counted is new; a gap too short to be a break counts with it.
        a = s.start if edge is None or s.start - edge >= min_break else edge
        touched = {day for day, _ in by_day(s.start, s.end)}
        for day, hours in by_day(a, s.end):
            per_day[day] = per_day.get(day, 0.0) + hours
            total += hours
            touched.add(day)
        edge = s.end if edge is None else max(edge, s.end)
        if (day_max is not None and any(per_day.get(d, 0.0) > day_max + 1e-9 for d in touched)) or (
            total_max is not None and total > total_max + 1e-9
        ):
            over_ids.add(s.pk)
    days = [
        {
            "day": k,
            "hours": round(v, 1),
            "limit": day_max,
            "over": day_max is not None and v > day_max + 1e-9,
        }
        for k, v in sorted(per_day.items())
    ]
    return {
        "days": days,
        "total": round(total, 1),
        "total_limit": total_max,
        "over_total": total_max is not None and total > total_max + 1e-9,
        "over_slot_ids": over_ids,
        "basis": "local" if zone.key != "UTC" else "UTC",
        "min_break": limit.min_break_minutes if limit else None,
    }


def set_closed(actor, slot: Slot, closed: bool) -> bool:
    """Close a slot to sign-ups or reopen it, leaving one audit row. Nobody in it is told and
    nobody is removed. False, and no row, when it was already so."""
    if slot.closed == closed:
        return False
    slot.closed = closed
    slot.save(update_fields=["closed"])
    record(actor, "slot.close" if closed else "slot.reopen", slot)
    return True


def remove_signup(actor, su: SignUp, *, reason: str = "", broken=None, via: str = "") -> bool:
    """Take a sign-up out of its slot: release the guardian it named, delete it, record it, tell
    the right people (the captains when the holder leaves, the holder when someone else removes
    them) and offer the seat on. False, and none of the rest, when a request made at the same
    moment already removed it."""
    from . import notify, waitlist
    from .adults import release_guardian

    slot, role = su.slot, su.role
    release_guardian(actor, su)
    if not SignUp.objects.filter(pk=su.pk).delete()[0]:
        return False
    record(
        actor,
        "signup.cancelled",
        su,
        before={"role": role, "user": su.user_id, **({"via": via} if via else {})},
    )
    if su.user == actor:
        notify.member_cancelled(actor, su, broken)
    else:
        notify.removed_by_captain(actor, su, reason)
    waitlist.on_place_opened(slot, role)
    return True
