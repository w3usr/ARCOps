"""The leaderboard (functional addendum A61): hours and QSOs per member over an academic year,
which starts on 1 August on the club's clock. Hours are credited as course hours are (FR-124),
so the two can never disagree; QSOs come from each event's uploaded log (services/qso_log.py).
It lists members only, and of them leaves off one who switched it off, an archived member and
a deleted one."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from django.db.models import Sum

from apps.accounts.models import User
from apps.ops.config import setting
from apps.ops.groups import people_who_may

from ..models import OperatorCount, SignUp
from .hours import _credited_seconds


def _zone() -> ZoneInfo:
    return ZoneInfo(str(setting("club.timezone", "UTC") or "UTC"))


def academic_year(t: datetime) -> int:
    """The year its academic year starts in: 2026 for anything from 1 August 2026 to 31 July 2027."""
    local = t.astimezone(_zone())
    return local.year if local.month >= 8 else local.year - 1


def year_bounds(year: int) -> tuple[datetime, datetime]:
    zone = _zone()
    return datetime(year, 8, 1, tzinfo=zone), datetime(year + 1, 8, 1, tzinfo=zone)


def _ranked(totals: dict) -> list:
    """(rank, member, total), highest first; a tie shares the rank and the next one skips it."""
    rows = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0].last_name, kv[0].first_name))
    out: list = []
    for i, (user, total) in enumerate(rows):
        rank = out[-1][0] if out and out[-1][2] == total else i + 1
        out.append((rank, user, total))
    return out


def board(year: int) -> dict:
    start, end = year_bounds(year)
    listed = {
        "user__on_leaderboard": True,
        "user__archived_at__isnull": True,
        "user__deleted_at__isnull": True,
        # members only (A61): a Provisional account who checked in is not one
        "user__in": people_who_may("view_directory"),
    }
    seconds: dict = {}
    signups = SignUp.objects.filter(
        slot__start__gte=start,
        slot__start__lt=end,
        slot__cancelled=False,
        checked_in_at__isnull=False,
        no_show=False,
        **listed,
    ).select_related("user", "slot")
    for su in signups:
        seconds[su.user] = seconds.get(su.user, 0.0) + _credited_seconds(su)
    hours = {u: round(s / 3600, 2) for u, s in seconds.items() if s}
    qsos = {
        row["user"]: row["n"]
        for row in OperatorCount.objects.filter(
            log__event__start__gte=start, log__event__start__lt=end, ignored=False, **listed
        )
        .values("user")
        .annotate(n=Sum("qsos"))
    }
    people = User.objects.in_bulk(qsos)
    return {
        "year": year,
        "hours": _ranked(hours),
        "qsos": _ranked({people[pk]: n for pk, n in qsos.items()}),
    }
