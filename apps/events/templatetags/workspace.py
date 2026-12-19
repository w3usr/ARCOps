"""The event as a workspace (docs/INTERFACE.md, D8): one header for the event page, every Manage
step and Who took part. The title with its state badge, a line of facts, a captain's actions at
the right (Announce, and a ⋮ menu of what the event's state allows), and the three as tabs."""

from django import template
from django.utils import timezone

register = template.Library()


@register.inclusion_tag("events/_event_header.html", takes_context=True)
def event_header(context, event, tab: str, prefix: str = ""):
    """`tab` is roster, manage, people or log; `prefix` goes before the title for a screen reader and
    the scenario scripts ("Manage", "Who took part"), and is not shown."""
    from ..models import Slot
    from ..services.manage import has_signups

    user = context["request"].user
    captain = user.is_authenticated and user.can_captain(event)
    start, end = event.start, event.end
    now = timezone.now()
    locations = list(event.locations.all())
    slots = (
        Slot.objects.filter(position__location__event=event, cancelled=False).count()
        if captain
        else 0
    )
    return {
        "event": event,
        "tab": tab,
        "prefix": prefix,
        "captain": captain,
        # A copy is a new event: an officer's to make, not a captain's (FR-42).
        "may_duplicate": captain and user.may("manage_events"),
        # Back to draft only while nobody has signed up; the server refuses it after.
        "may_unpublish": captain and event.state == "published" and not has_signups(event),
        "start": start,
        "end": end,
        "upcoming": bool(start and now < start),
        "running": bool(start and start <= now < end),
        "place": locations[0].name if len(locations) == 1 else "",
        "places": len(locations),
        "slots": slots,
        "captains": event.captaincies.count() if captain else 0,
        "request": context["request"],
        "csrf_token": context.get("csrf_token"),
    }
