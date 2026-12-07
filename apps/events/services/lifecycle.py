"""Event lifecycle (FR-44), opening announcements (FR-80), and the publish announcement."""

from __future__ import annotations

from datetime import datetime

from django.conf import settings as dj
from django.urls import reverse
from django.utils import timezone

from apps.comms.services import send
from apps.ops.audit import record
from apps.ops.groups import people_who_may
from apps.ops.templatetags.labels import role_label

from ..models import Event, Opening, Slot


def visible_events(user):
    """The events a person may see: everything for whoever manages events; for anybody else the
    published, locked and completed ones, and the drafts of events they captain. The Events page
    and the API both ask here (TR-8)."""
    events = Event.objects.all()
    if not user.may("manage_events"):
        events = events.filter(state__in=["published", "locked", "completed"]) | events.filter(
            captaincies__user=user
        )
    return events.distinct()


def set_state(actor, event: Event, what: str) -> str:
    """lock | unlock | complete. Returns a message for the page; raises ValueError if the move
    is not allowed from the current state."""
    st = Event.State
    if what == "lock" and event.state == st.PUBLISHED:
        event.state = st.LOCKED
        event.save(update_fields=["state"])
        record(actor, "event.locked", event)
        return "Locked. Members can see the roster; changes to sign-ups now go through you."
    if what == "unlock" and event.state == st.LOCKED:
        event.state = st.PUBLISHED
        event.save(update_fields=["state"])
        record(actor, "event.unlocked", event)
        return "Unlocked. Members can change their sign-ups again."
    if what == "complete" and event.state in (st.PUBLISHED, st.LOCKED):
        event.state = st.COMPLETED
        event.completed_at = timezone.now()
        event.save(update_fields=["state", "completed_at"])
        # The people with slots still to come are told their slots will not run; otherwise they
        # find out by turning up. Reminders stop with the state.
        by_user: dict[int, list] = {}
        for su in event.signups_ahead().select_related("user"):
            by_user.setdefault(su.user_id, []).append(su)
        for sus in by_user.values():
            send(
                "event.completed_early",
                sus[0].user,
                "cancellation",
                {"actor": actor.full_name, "event": event, "count": len(sus)},
                queued=True,  # sent by outbox:send, not in the request
            )
        record(actor, "event.completed", event, after={"people_told": len(by_user)})
        if by_user:
            n = len(by_user)
            return f"Marked completed. {n} {'person' if n == 1 else 'people'} with slots still to come {'was' if n == 1 else 'were'} told."
        return "Marked completed."
    raise ValueError(f"cannot {what} an event that is {event.get_state_display().lower()}")


def complete_ended(now: datetime | None = None) -> int:
    """FR-44: automatic completion once the last slot has ended."""
    now = now or timezone.now()
    n = 0
    for e in Event.objects.filter(
        state__in=[Event.State.PUBLISHED, Event.State.LOCKED], display_only=False
    ):
        last = (
            Slot.objects.filter(position__location__event=e, cancelled=False)
            .order_by("-end")
            .first()
        )
        end = last.end if last else e.end
        if end and end < now:
            e.state = Event.State.COMPLETED
            e.completed_at = now
            e.save(update_fields=["state", "completed_at"])
            record(None, "event.completed", e, after={"automatic": True})
            n += 1
    return n


def announce_published(actor, event: Event) -> int:
    """FR-44: the optional announcement when an event becomes visible."""
    from .notify import mail_when

    start, end = event.start, event.end
    when = mail_when(start, end, event, " to ") if start and end else ""
    link = dj.SITE_URL + reverse("event_detail", args=[event.pk])
    members = people_who_may("view_directory")
    n = 0
    for u in members:
        # Its own category, so that turning off an officer's announcements does not silently
        # turn off the club's calendar as well (the unsubscribe page promised as much).
        send(
            "event.published",
            u,
            "event_published",
            {"event": event, "when": when, "link": link},
            queued=True,  # sent by outbox:send, not in the request
        )
        n += 1
    record(actor, "event.announced", event, after={"recipients": n})
    return n


def announce_openings(now: datetime | None = None) -> int:
    """FR-80: when an opening with `announce` fires, tell the newly eligible audience once."""
    now = now or timezone.now()
    n = 0
    due = Opening.objects.filter(
        announce=True, announced_at__isnull=True, opens_at__lte=now
    ).select_related("event")
    for o in due:
        if o.event.state not in (Event.State.PUBLISHED, Event.State.LOCKED):
            continue
        # Claimed before anyone is told, in one conditional update, so a second run at the same
        # moment (the timer and a manage.py call) finds it taken and sends nothing.
        # ponytail: at most once; a run that dies mid-send leaves the rest untold, not told twice.
        if not Opening.objects.filter(pk=o.pk, announced_at__isnull=True).update(announced_at=now):
            continue
        audience = people_who_may("view_directory")
        if o.categories:
            audience = audience.filter(category__in=o.categories)
        link = dj.SITE_URL + reverse("event_detail", args=[o.event.pk])
        for u in audience:
            send(
                "opening.announced",
                u,
                "opening",
                {"role": role_label(o.role), "event": o.event, "link": link},
            )
        n += 1
    return n
