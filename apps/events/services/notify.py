"""
Notices about slots and events (FR-56, FR-58, FR-72, FR-73, FR-74, FR-91, FR-110, FR-113).

Everything here composes through apps.comms.services.send, so each notice renders from a
sysadmin-editable template, lands in the recipient's outbox, and honours their preferences.
The two periodic entry points, send_reminders and send_warnings, are what the timers call.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta

from django.conf import settings as dj
from django.core import signing
from django.db import transaction
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape, format_html

from apps.accounts.models import User
from apps.comms.services import send
from apps.ops.audit import record
from apps.ops.config import setting
from apps.ops.groups import people_who_may
from apps.ops.templatetags.labels import role_label
from apps.ops.when import day as plain_day

from ..models import Event, SignUp, Slot, SlotWarning, Waitlist
from .roster import UTC, _span, class_counts, display_zone
from .viability import evaluate, held_for, needs_from_reasons

CONFIRM_SALT = "signup-confirm"


# ------------------------------------------------------------------------- people ---


def captains_of(event: Event) -> list[User]:
    return [c.user for c in event.captaincies.select_related("user")]


def advisors() -> list[User]:
    """The faculty advisors, for the "who to call" line in a slot reminder. This once read the club
    position, before approving access became an access level; the position no
    longer says anything about what a person may do, so it cannot say who is on call either.
    A sysadmin holds every capability by being a superuser, which does not make them an advisor,
    so they are named only when an access level gives them approval."""
    return list(people_who_may("approve_agreements", superusers=False))


def officers() -> list[User]:
    return list(people_who_may("manage_events"))


def contact_line(u: User) -> str:
    bits = [u.full_name + (f" {u.callsign}" if u.callsign else "")]
    if u.email:
        bits.append(u.email)
    if u.cell_phone:
        bits.append(u.cell_phone)
    return ", ".join(bits)


# -------------------------------------------------------------------------- times ---


def mail_when(start: datetime, end: datetime, event: Event) -> str:
    """UTC first and the event's zone beside it, as on the pages (functional addendum A12, for
    mail as well)."""
    utc = _span(start, end, UTC)
    local = display_zone(event)
    return utc if local == UTC else f"{utc} ({_span(start, end, local)})"


def when_text(slot: Slot, zone=None) -> str:
    """The slot in one zone when given one, else both, UTC first."""
    if zone is not None:
        return _span(slot.start, slot.end, zone)
    return mail_when(slot.start, slot.end, slot.event)


def slot_link(slot: Slot) -> str:
    return dj.SITE_URL + reverse("slot_detail", args=[slot.event.pk, slot.pk])


# ---------------------------------------------------------------- confirm tokens ---


def _when(slot: Slot) -> list[int]:
    return [int(slot.start.timestamp()), int(slot.end.timestamp())]


def confirm_token(su: SignUp, action: str = "confirm") -> str:
    """A reminder's link (FR-100): bound to one action, `confirm` or `cannot`, and to the slot's
    time when it was sent."""
    return signing.dumps(
        {"s": su.pk, "u": su.user_id, "a": action, "w": _when(su.slot)}, salt=CONFIRM_SALT
    )


def signup_from_token(token: str, action: str = "confirm") -> SignUp | None:
    """The sign-up a token names, if the token is genuine, made for this `action`, unexpired (the
    slot has not ended), and the sign-up still exists at the time the link was sent for. A slot
    moved, split or merged since asks again, so the old link no longer answers for it (293)."""
    try:
        data = signing.loads(token, salt=CONFIRM_SALT, max_age=timedelta(days=60))
    except signing.BadSignature:
        return None
    if data.get("a") != action:
        return None
    su = (
        SignUp.objects.filter(pk=data.get("s"), user_id=data.get("u"))
        .select_related("slot")
        .first()
    )
    if su is None or su.slot.end < timezone.now() or data.get("w") != _when(su.slot):
        return None
    return su


def confirm_all_token(signups: list[SignUp]) -> str:
    """A day's reminder's one confirm link (functional addendum A49): it names each sign-up with
    its slot's time when it was sent, so a slot moved since is left out and asks again."""
    return signing.dumps(
        {"ss": [[su.pk, *_when(su.slot)] for su in signups], "u": signups[0].user_id, "a": "all"},
        salt=CONFIRM_SALT,
    )


def signups_from_all_token(token: str) -> tuple[list[SignUp], int] | None:
    """The sign-ups a confirm-all token still answers for, and how many of those it named that
    still exist but no longer match (moved or ended); None for a token that is not genuine. A
    sign-up canceled since is simply gone: the member did that themselves, with the slot's own
    link, so nothing is said about it."""
    try:
        data = signing.loads(token, salt=CONFIRM_SALT, max_age=timedelta(days=60))
    except signing.BadSignature:
        return None
    if data.get("a") != "all":
        return None
    named = {pk: [start, end] for pk, start, end in data.get("ss", [])}
    now = timezone.now()
    still = list(
        SignUp.objects.filter(pk__in=named, user_id=data.get("u"))
        .select_related("slot__position__location__event", "user")
        .order_by("slot__start")
    )
    good = [su for su in still if su.slot.end >= now and named[su.pk] == _when(su.slot)]
    return good, len(still) - len(good)


# ------------------------------------------------------------------- reminders ---


def reminder_hours(event: Event) -> int:
    return int(event.reminder_hours_before or setting("defaults.reminder_hours_before", 24))


def send_reminders(now: datetime | None = None) -> dict:
    """FR-72 as amended by functional addendum A49: one reminder per member, event and
    club-local day, sent the event's reminder time before their first slot that day. A
    sign-up made after its day's reminder went out is a day of its own the next run."""
    from django.db.models import Max

    now = now or timezone.now()
    # As far ahead as any event asks, and a day past it, so a day's later slots join its first.
    longest = max(
        int(setting("defaults.reminder_hours_before", 24)),
        Event.objects.aggregate(m=Max("reminder_hours_before"))["m"] or 0,
    )
    horizon = now + timedelta(hours=longest + 25)
    due = (
        SignUp.objects.filter(
            reminder_sent_at__isnull=True,
            slot__cancelled=False,
            slot__start__gt=now,
            slot__start__lte=horizon,
            slot__position__location__event__state__in=[Event.State.PUBLISHED, Event.State.LOCKED],
        )
        .select_related("slot__position__location__event", "user")
        .order_by("slot__start")
    )
    days: dict[tuple, list[SignUp]] = {}
    for su in due:
        event = su.slot.event
        local_day = su.slot.start.astimezone(display_zone(event)).date()
        days.setdefault((su.user_id, event.pk, local_day), []).append(su)
    sent = 0
    for signups in days.values():
        first = signups[0].slot
        if first.start - now > timedelta(hours=reminder_hours(first.event)):
            continue
        if len(signups) == 1:
            send_one_reminder(signups[0], now)
        else:
            send_day_reminder(signups, now)
        sent += 1
    return {"sent": sent}


def _contest_kbyg(event: Event) -> str:
    """FR-37: the exchange and logging lines from the contest fields, for the reminder."""
    f = event.contest_fields or {}
    bits = []
    # format_html escapes each value: they are typed by a captain and reach every participant's
    # mail through the template's |safe.
    if f.get("exchange"):
        bits.append(format_html("<p><strong>Exchange:</strong> {}</p>", f["exchange"]))
    if f.get("mode") or f.get("bands"):
        bits.append(
            format_html(
                "<p><strong>Mode and bands:</strong> {} {}</p>",
                f.get("mode", ""),
                f.get("bands", ""),
            )
        )
    if f.get("cabrillo_name") or f.get("log_deadline"):
        bits.append(
            format_html(
                "<p><strong>Logging:</strong> Cabrillo {}; deadline {}</p>",
                f.get("cabrillo_name", ""),
                f.get("log_deadline", ""),
            )
        )
    return "".join(bits)


_HEADING = re.compile(r"(<h[1-6][^>]*>.*?</h[1-6]>)", re.I | re.S)
_BLANK = re.compile(r"^(?:\s|&nbsp;|<br\s*/?>|<p>(?:\s|&nbsp;|<br\s*/?>)*</p>)*$", re.I)


def drop_empty_sections(html: str) -> str:
    """The know-before-you-go outline with its unfilled sections left out: a heading
    goes when nothing but blank paragraphs follows it before the next heading. ponytail: flat
    sections only; a heading whose text sits under a deeper subheading is dropped too."""
    parts = _HEADING.split(html or "")
    out = [] if _BLANK.match(parts[0]) else [parts[0]]
    for heading, body in zip(parts[1::2], parts[2::2], strict=True):
        if not _BLANK.match(body):
            out += [heading, body]
    return "".join(out)


def _slot_lines(su: SignUp) -> dict:
    """What a reminder says about one slot of the reader's. A reader not yet admitted as a member
    gets counts by class instead of names, and no control operator, as on the roster (FR-121)."""
    slot = su.slot
    member = su.user.is_member
    co = evaluate(slot).control_operator if member else None
    place = slot.position.location
    local = display_zone(slot.event)
    others = list(slot.signups.select_related("user").exclude(pk=su.pk))
    return {
        "role": role_label(su.role),
        "when_lead": when_text(slot, UTC),
        "when_local": when_text(slot, local),
        "when_utc": when_text(slot, UTC),
        "location": ", ".join(x for x in (place.name, place.address) if x),
        "position": slot.position.name,
        "control_operator": co.short_name if co else "",
        "others": (
            ", ".join(s.user.short_name_lettered for s in others)
            if member
            else class_counts(others)
        ),
        "confirm_link": dj.SITE_URL + reverse("confirm_by_token", args=[confirm_token(su)]),
        "cannot_link": dj.SITE_URL + reverse("cannot_by_token", args=[confirm_token(su, "cannot")]),
    }


def _shared_lines(event: Event, places: list, member: bool = True) -> dict:
    """What a reminder says once, however many slots it covers: each location's directions and
    notes, then the event's (FR-51, FR-77), and who to contact. The person is signed up there, so
    a private residence's are theirs to read. A reader not yet admitted as a member sees no other
    names or contact details (§2.1, FR-121), so the club's own address stands in for the
    captains and advisors."""
    kbyg = ""
    for place in places:
        directions = drop_empty_sections(place.directions_html)
        kbyg += (
            f"<h2>Getting to {escape(place.name)}</h2>{directions}" if directions else ""
        ) + drop_empty_sections(place.kbyg_html)
    kbyg += drop_empty_sections(event.kbyg_html) + _contest_kbyg(event)
    if not member:
        club = setting("club.contact_email", "")
        return {"kbyg": kbyg, "captains": [club] if club else [], "advisors": []}
    caps = captains_of(event)
    return {
        "kbyg": kbyg,
        "captains": [contact_line(c) for c in caps],
        "advisors": [contact_line(a) for a in advisors() if a not in caps],
    }


def send_one_reminder(su: SignUp, now: datetime | None = None) -> None:
    now = now or timezone.now()
    event = su.slot.event
    ctx = {
        "event": event,
        **_slot_lines(su),
        **_shared_lines(event, [su.slot.position.location], su.user.is_member),
    }
    send("reminder", su.user, "reminder", ctx, link=slot_link(su.slot))
    su.reminder_sent_at = now
    su.save(update_fields=["reminder_sent_at"])


def send_day_reminder(signups: list[SignUp], now: datetime | None = None) -> None:
    """Functional addendum A49: a member's slots in one event on one club-local day, in one
    message; each slot keeps its own cannot-make-it link, and one link confirms them all."""
    now = now or timezone.now()
    event = signups[0].slot.event
    places = list(dict.fromkeys(su.slot.position.location for su in signups))
    slots = [_slot_lines(su) for su in signups]
    ctx = {
        "event": event,
        "count": len(signups),
        "day": plain_day(signups[0].slot.start.astimezone(display_zone(event)).date()),
        "when_lead": slots[0]["when_lead"],
        "slots": slots,
        "confirm_link": dj.SITE_URL
        + reverse("confirm_all_by_token", args=[confirm_all_token(signups)]),
        **_shared_lines(event, places, signups[0].user.is_member),
    }
    send("reminder.day", signups[0].user, "reminder", ctx)
    SignUp.objects.filter(pk__in=[su.pk for su in signups]).update(reminder_sent_at=now)


# -------------------------------------------------------------------- warnings ---


def _state_key(status, unconfirmed: bool) -> str:
    return f"{status.status}|{','.join(sorted(status.missing))}|{'unconf' if unconfirmed else ''}"


def send_warnings(now: datetime | None = None) -> dict:
    """FR-73: for each future slot inside the horizon that cannot run, or
    has an unconfirmed sign-up within 24 hours, warn the people in it and the captains, at most
    once per state per 12 hours. Notes added inside 48 hours ride along to the captains
    (FR-110). Then FR-113's no-show notices."""
    now = now or timezone.now()
    horizon = timedelta(hours=int(setting("defaults.at_risk_horizon_hours", 72)))
    slots = list(
        Slot.objects.filter(
            cancelled=False,
            start__gt=now,
            start__lte=now + horizon,
            position__location__event__state__in=[Event.State.PUBLISHED, Event.State.LOCKED],
        )
        .select_related("position__location__event")
        .prefetch_related("signups__user", "signups__user__license", "signups__responsible_adults")
    )
    held = held_for(slots)  # everyone's credentials in one query
    per_captain: dict[int, list[dict]] = {}
    captains_cache: dict[int, list[User]] = {}
    warned = 0
    for slot in slots:
        signups = list(slot.signups.all())
        if not signups:
            continue
        status = evaluate(slot, signups, held)
        unconfirmed = slot.start - now <= timedelta(hours=24) and any(
            not s.confirmed_at and not s.checked_in_at for s in signups
        )
        if status.status != "not_viable" and not unconfirmed:
            continue
        key = _state_key(status, unconfirmed)
        recent = SlotWarning.objects.filter(
            slot=slot, state_key=key, sent_at__gte=now - timedelta(hours=12)
        ).exists()
        if recent:
            continue
        short = status.status == "not_viable"
        # What the slot needs, in the roster's words, for everyone who reads it (FR-62);
        # the captains' line adds who has not confirmed.
        needs = status.needs if short else ""
        reasons = []
        if unconfirmed:
            names = ", ".join(
                s.user.short_name for s in signups if not s.confirmed_at and not s.checked_in_at
            )
            reasons.append(f"unconfirmed: {names}")
        event = slot.event
        when = when_text(slot)
        link = slot_link(slot)
        for s in signups:
            if short:
                send(
                    "warning.person",
                    s.user,
                    "warning",
                    {
                        "event": event,
                        "when": when,
                        "position": slot.position.name,
                        "status": needs,
                        "reasons": "; ".join(needs_from_reasons(status.reasons)),
                        "link": link,
                    },
                    link=link,
                )
        notes = "; ".join(
            f"{s.user.short_name}: {s.note}"
            for s in signups
            if s.note and (s.note_at or s.created) >= slot.start - timedelta(hours=48)
        )
        row = {
            "event": event.title,
            "when": when,
            "position": slot.position.name,
            "status": needs[:1].upper() + needs[1:] if short else "Covered",
            "reasons": "; ".join(reasons),
            "notes": notes,
            "link": link,
        }
        caps = captains_cache.setdefault(event.pk, captains_of(event) or officers())
        for c in caps:
            per_captain.setdefault(c.pk, []).append(row)
        SlotWarning.objects.create(slot=slot, state_key=key, sent_at=now)
        warned += 1
    users = {u.pk: u for caps in captains_cache.values() for u in caps}
    for pk, rows in per_captain.items():
        send(
            "warning.captains",
            users[pk],
            "warning",
            {"count": len(rows), "horizon": int(horizon.total_seconds() // 3600), "slots": rows},
        )
    no_shows = notify_no_shows(now)
    return {"slots_warned": warned, "captains_told": len(per_captain), "no_show_notices": no_shows}


def notify_no_shows(now: datetime | None = None) -> int:
    """FR-113: N minutes into a slot, one notice to the captains naming confirmed people who have
    not checked in."""
    now = now or timezone.now()
    minutes = int(setting("defaults.late_arrival_notice_minutes", 15))
    due = SignUp.objects.filter(
        confirmed_at__isnull=False,
        checked_in_at__isnull=True,
        no_show_notified_at__isnull=True,
        slot__cancelled=False,
        # Only an event still running: not one canceled since, as reminders and warnings.
        slot__position__location__event__state__in=[Event.State.PUBLISHED, Event.State.LOCKED],
        slot__start__lte=now - timedelta(minutes=minutes),
        slot__end__gt=now,
    ).select_related("slot__position__location__event", "user")
    by_slot: dict[int, list[SignUp]] = {}
    for su in due:
        by_slot.setdefault(su.slot_id, []).append(su)
    sent = 0
    for signups in by_slot.values():
        slot = signups[0].slot
        event = slot.event
        names = ", ".join(s.user.short_name for s in signups)
        for c in captains_of(event) or officers():
            send(
                "captain.no_show",
                c,
                "warning",
                {
                    "names": names,
                    "event": event,
                    "minutes": minutes,
                    "when": when_text(slot),
                    "position": slot.position.name,
                    "link": slot_link(slot),
                },
            )
        SignUp.objects.filter(pk__in=[s.pk for s in signups]).update(no_show_notified_at=now)
        sent += 1
    return sent


# ---------------------------------------------------------- cancellations, moves ---


def member_cancelled(actor: User, su: SignUp, broken=None) -> None:
    """FR-56: the member cancels; the captains always hear, flagged late inside the cutoff."""
    slot, event = su.slot, su.slot.event
    cutoff = int(setting("defaults.cancellation_cutoff_hours", 24))
    late = slot.start - timezone.now() <= timedelta(hours=cutoff)
    for c in captains_of(event) or officers():
        send(
            "captain.member_cancelled",
            c,
            "cancellation",
            {
                "person": su.user.short_name_lettered,
                "role": role_label(su.role),
                "event": event,
                "when": when_text(slot),
                "position": slot.position.name,
                "late": late,
                "cutoff": cutoff,
                "broken": broken.needs if broken else "",
                "link": slot_link(slot),
            },
        )


def removed_by_captain(actor: User, su: SignUp, reason: str = "") -> None:
    """FR-58, FR-74: someone else removed the sign-up; the member is told."""
    slot, event = su.slot, su.slot.event
    send(
        "signup.removed",
        su.user,
        "moved",
        {
            "actor": actor.full_name,
            "event": event,
            "when": when_text(slot),
            "position": slot.position.name,
            "role": role_label(su.role),
            "reason": reason,
            "link": dj.SITE_URL + reverse("event_detail", args=[event.pk]),
        },
    )


def assigned_by_captain(actor: User, su: SignUp) -> None:
    """FR-58: a captain signed the member up."""
    slot, event = su.slot, su.slot.event
    send(
        "signup.assigned",
        su.user,
        "moved",
        {
            "actor": actor.full_name,
            "event": event,
            "when": when_text(slot),
            "position": slot.position.name,
            "role": role_label(su.role),
            "link": slot_link(slot),
        },
    )


def cancel_slot_with_people(actor: User, slot: Slot, reason: str = "") -> int:
    """FR-52, FR-74: cancel a slot that has sign-ups; every person is told, with the reason.
    A slot with attendance to keep is refused (Slot.kept): its sign-ups would be deleted."""
    if slot.kept:
        raise ValueError(slot.kept)
    signups = list(slot.signups.select_related("user"))
    event = slot.event
    when = when_text(slot)
    with transaction.atomic():
        for su in signups:
            record(
                actor,
                "signup.cancelled",
                su,
                before={"role": su.role, "user": su.user_id, "by": "slot canceled"},
            )
        slot.signups.all().delete()
        slot.cancelled = True
        slot.save(update_fields=["cancelled"])
        record(actor, "slot.cancelled", slot, after={"reason": reason, "people": len(signups)})
    # Told once the cancellation is saved, so nobody hears of one that did not happen.
    for su in signups:
        send(
            "slot.cancelled",
            su.user,
            "cancellation",
            {
                "actor": actor.full_name,
                "event": event,
                "when": when,
                "position": slot.position.name,
                "reason": reason,
                "link": dj.SITE_URL + reverse("event_detail", args=[event.pk]),
            },
        )
    return len(signups)


def event_cancelled(actor: User, event: Event, reason: str = "") -> int:
    """FR-44, FR-74: everyone signed up for a future slot is told once. So is everyone waiting
    on one of its waitlists (FR-57), whose places there are withdrawn."""
    now = timezone.now()
    signups = SignUp.objects.filter(
        slot__position__location__event=event, slot__end__gte=now, slot__cancelled=False
    ).select_related("user")
    by_user: dict[int, list[SignUp | Waitlist]] = {}
    for su in signups:
        by_user.setdefault(su.user_id, []).append(su)
    for entry in Waitlist.objects.filter(
        slot__position__location__event=event,
        slot__end__gte=now,
        state__in=[Waitlist.State.PENDING, Waitlist.State.OFFERED],
    ).select_related("user"):
        entry.state = Waitlist.State.WITHDRAWN
        entry.save(update_fields=["state"])
        record(actor, "waitlist.withdrawn", entry, after={"by": "event canceled"})
        by_user.setdefault(entry.user_id, []).append(entry)
    for sus in by_user.values():
        send(
            "event.cancelled",
            sus[0].user,
            "cancellation",
            {"actor": actor.full_name, "event": event, "reason": reason, "count": len(sus)},
            queued=True,  # sent by outbox:send, not in the request
        )
    return len(by_user)


def withdrawable_signups(user: User) -> list[SignUp]:
    """The sign-ups removing access takes away: future, in a slot not canceled, and not one that
    stays in the record (SignUp.kept: attendance in a slot under way). Deletion's confirmation
    counts the same list, so the number it promises is the number withdrawn."""
    return [
        su
        for su in SignUp.objects.filter(
            user=user, slot__end__gte=timezone.now(), slot__cancelled=False
        ).select_related("slot__position__location__event")
        if not su.kept
    ]


def access_removed(actor: User, user: User) -> int:
    """FR-91: the person's future sign-ups go, and each event's captains are told. A sign-up that
    stays in the record (SignUp.kept: attendance in a slot under way) is left alone."""
    signups = withdrawable_signups(user)
    by_event: dict[int, list[SignUp]] = {}
    for su in signups:
        by_event.setdefault(su.slot.event.pk, []).append(su)
    from . import waitlist
    from .adults import release_guardian

    # Saved first, told after: nobody hears of a withdrawal that did not happen.
    with transaction.atomic():
        for su in signups:
            record(
                actor,
                "signup.cancelled",
                su,
                before={"role": su.role, "user": su.user_id, "by": "access removed"},
            )
            release_guardian(actor, su)
        SignUp.objects.filter(pk__in=[s.pk for s in signups]).delete()
        waitlist.access_removed(actor, user)  # off every waitlist
    for sus in by_event.values():
        event = sus[0].slot.event
        for c in captains_of(event) or officers():
            if c.pk == user.pk:
                continue
            send(
                "captain.access_removed",
                c,
                "moved",
                {
                    "person": user.full_name,
                    "actor": actor.full_name if actor else "the system",
                    "count": len(sus),
                    "event": event,
                    "slots": "; ".join(when_text(s.slot) for s in sus),
                    "link": dj.SITE_URL + reverse("event_detail", args=[event.pk]),
                },
            )
    for su in signups:  # each place freed is offered, as a cancellation's is
        waitlist.on_place_opened(su.slot, su.role)
    return len(signups)


# ---------------------------------------------------------------------- digest ---


def send_digest(now: datetime | None = None) -> dict:
    """FR-79: upcoming events, slots still needing people, and the member's own commitments."""
    now = now or timezone.now()
    until = now + timedelta(days=14)
    events = [
        e
        for e in Event.objects.filter(state__in=[Event.State.PUBLISHED, Event.State.LOCKED])
        if e.start and e.start <= until and (e.end or now) >= now
    ]
    rows = []
    total_open = 0
    for e in events:
        slots = list(
            Slot.objects.filter(
                position__location__event=e, cancelled=False, closed=False, start__gte=now
            ).prefetch_related(
                "signups__user", "signups__user__license", "signups__responsible_adults"
            )
        )
        held = held_for(slots)
        open_n = needs_n = 0
        for s in slots:
            st = evaluate(s, list(s.signups.all()), held)
            if st.status == "empty":
                open_n += 1
            elif st.status == "not_viable":
                needs_n += 1
        total_open += open_n
        start, end = e.start, e.end
        rows.append(
            {
                "title": e.title,
                "when": mail_when(start, end, e) if start and end else "",
                "open": open_n,
                "needs": needs_n,
                "link": dj.SITE_URL + reverse("event_detail", args=[e.pk]),
            }
        )
    members = people_who_may("view_directory")
    sent = 0
    for u in members:
        mine = [
            f"{s.slot.event.title}, {when_text(s.slot)}, {s.slot.position.name} as {role_label(s.role)}"
            for s in SignUp.objects.filter(user=u, slot__start__gte=now, slot__cancelled=False)
            .exclude(slot__position__location__event__state__in=Event.NOT_RUNNING)
            .select_related("slot__position__location__event")
            .order_by("slot__start")[:20]
        ]
        send("digest.weekly", u, "digest", {"events": rows, "open_slots": total_open, "mine": mine})
        sent += 1
    return {"members": sent, "events": len(rows)}
