"""An event's station log, as ADIF, counted per operator for the leaderboard (functional addendum
A61). ADIF is tags of the form `<NAME:length>value`, a record ending at `<EOR>`, after an optional
header ending at `<EOH>`; a value is exactly `length` characters, so it may hold a "<".

N1MM Logger+ writes the person at the position into each QSO's OPERATOR field, carried forward
until someone changes it. A QSO with no OPERATOR, or one matching no member, is listed for a
captain to credit to someone or set aside."""

from __future__ import annotations

import re

from django.db import transaction

from apps.accounts.models import User

from ..models import Event, LogImport, OperatorCount

_TAG = re.compile(r"<([A-Za-z0-9_]+)(?::(\d+))?(?::[A-Za-z])?>")


def parse_adif(text: str) -> list[dict[str, str]]:
    """The log's records, each a dict of its fields with lowercase names. Refuses a file with no
    record in it, which is what a spreadsheet or a Cabrillo file looks like here."""
    eoh = re.search(r"<eoh>", text, re.I)
    at = eoh.end() if eoh else 0
    records: list[dict[str, str]] = []
    record: dict[str, str] = {}
    while m := _TAG.search(text, at):
        name, length = m.group(1).lower(), m.group(2)
        at = m.end()
        if name == "eor":
            records.append(record)
            record = {}
        elif length is not None:
            record[name] = text[at : at + int(length)]
            at += int(length)
    if not records:
        raise ValueError("This is not an ADIF log: it holds no QSO records.")
    return records


def qsos_by_operator(records: list[dict[str, str]]) -> tuple[dict[str, int], int]:
    """QSOs per operator callsign (uppercase, at most 20 characters, "" for none), and the dupes
    left out: a second QSO with the same callsign on the same band and mode counts once (A61)."""
    seen: set[tuple[str, str, str]] = set()
    counts: dict[str, int] = {}
    dupes = 0
    for r in records:
        call, band, mode = (r.get(f, "").strip().upper() for f in ("call", "band", "mode"))
        key = (call, band, mode)
        if key in seen:
            dupes += 1
            continue
        seen.add(key)
        # N1MM+ takes any text here; no callsign is this long, so it is left for the captain
        op = r.get("operator", "").strip().upper()[:20]
        counts[op] = counts.get(op, 0) + 1
    return counts, dupes


@transaction.atomic
def import_log(event: Event, actor, data: bytes) -> LogImport:
    """Count the log and put it in place of the event's last one. A callsign a captain credited
    or set aside in the last upload keeps that choice, so a corrected log asks nothing again."""
    # ADIF is ASCII; Latin-1 reads any byte, so a stray one cannot shift the lengths
    counts, dupes = qsos_by_operator(parse_adif(data.decode("latin-1")))
    earlier = {
        c.callsign: (c.user, c.ignored)
        for c in OperatorCount.objects.filter(log__event=event).select_related("user")
    }
    log, _ = LogImport.objects.update_or_create(
        event=event,
        defaults={
            "uploaded_by": actor,
            "qsos": sum(counts.values()),
            "dupes": dupes,
        },
    )
    log.counts.all().delete()
    members: dict[str, User | None] = {}
    for u in User.objects.filter(deleted_at__isnull=True).exclude(callsign=""):
        # a callsign two accounts hold is nobody's for certain: the captain chooses
        members[u.callsign.upper()] = None if u.callsign.upper() in members else u
    for call, n in counts.items():
        user, ignored = earlier.get(call, (None, False))
        if members.get(call):
            user, ignored = members[call], False
        OperatorCount.objects.create(log=log, callsign=call, user=user, ignored=ignored, qsos=n)
    return log
