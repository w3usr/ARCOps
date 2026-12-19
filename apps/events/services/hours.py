"""Hours for a course (FR-124): check-in credits the slot's full length unless a captain marked a
no-show; officers read and export the totals per entry-link label."""

from __future__ import annotations

from ..models import SignUp


def _credited_seconds(signup: SignUp) -> float:
    if not signup.checked_in_at or signup.no_show:
        return 0.0
    return (signup.slot.end - signup.slot.start).total_seconds()


def credited_hours(signup: SignUp) -> float:
    return round(_credited_seconds(signup) / 3600, 2)


def course_report(label: str) -> dict:
    signups = (
        SignUp.objects.filter(user__joined_via__label=label, slot__cancelled=False)
        .select_related("user", "slot", "slot__position", "slot__position__location__event")
        .prefetch_related("user__addresses")  # the export shows each person's address
        .order_by("user__last_name", "user__first_name", "slot__start")
    )
    rows: list = []
    totals: dict = {}
    for su in signups:
        rows.append({"signup": su, "hours": credited_hours(su)})
        totals[su.user] = totals.get(su.user, 0.0) + _credited_seconds(su)  # rounded once, below
    return {
        "label": label,
        "rows": rows,
        "totals": sorted(
            ((u, round(sec / 3600, 2)) for u, sec in totals.items()),
            key=lambda kv: (kv[0].last_name, kv[0].first_name),
        ),
    }
