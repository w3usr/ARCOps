"""
The FCC ULS import (FR-14, TR-13): the weekly complete Amateur file and the daily transaction
files, streamed from the FCC's public server into a local table, one row per callsign.

Files: `l_amat.zip` (complete, produced Sundays, about 200 MB) and `l_am_<day>.zip` (that day's
transactions, small). Each zip holds pipe-delimited `HD.dat` (header: callsign, status, grant and
expiry dates), `AM.dat` (amateur: operator class), and `EN.dat` (entity: licensee name, FRN), all
keyed by the unique system identifier. A callsign can appear on several records (its history and
renewals), so the run stages every record and then keeps, per callsign, the active one, else the
most recently granted.

Memory: the archive goes to disk in chunks and each member is read line by line; staging is a
database table written in batches, so the working set is one batch, whatever the file size.
"""

from __future__ import annotations

import datetime as dt
import logging
import os
import shutil
import tempfile
import urllib.request
import zipfile
from collections.abc import Iterable
from pathlib import Path

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.ops.branding import PRODUCT_NAME, PRODUCT_URL

from .models import UlsLicense, UlsStaging

log = logging.getLogger(__name__)

BASE = "https://data.fcc.gov/download/pub/uls"
WEEKLY_URL = f"{BASE}/complete/l_amat.zip"
DAILY_URL = f"{BASE}/daily/l_am_{{day}}.zip"  # day: sun mon tue wed thu fri sat
BATCH = 2000

STATUS = {
    "A": "active",
    "E": "expired",
    "C": "cancelled",
    "T": "cancelled",
    "X": "cancelled",
    "P": "cancelled",
    "L": "pending",
}
CLASS = {
    "A": "Advanced",
    "E": "Extra",
    "G": "General",
    "N": "Novice",
    "P": "Technician",
    "T": "Technician",
}


def _date(text: str) -> dt.date | None:
    text = (text or "").strip()
    if not text:
        return None
    try:
        return dt.datetime.strptime(text, "%m/%d/%Y").date()
    except (ValueError, TypeError):
        return None


def download(url: str, dest: Path) -> Path:
    """Stream the archive to disk in chunks; never hold it in memory."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if (
        dest.exists()
        and dest.stat().st_size > 0
        and (dt.datetime.now(dt.UTC).timestamp() - dest.stat().st_mtime < 12 * 3600)
    ):
        log.info("reusing %s downloaded within 12 hours", dest.name)
        return dest  # a retry after a failed run should not fetch 200 MB again
    if not url.startswith("https://data.fcc.gov/"):
        raise ValueError(f"refusing to fetch {url!r}: only the FCC's server is expected here")
    # The FCC's front end answers 403 to a GET without an Accept header and an explicit
    # Accept-Encoding (urllib sends neither by default).
    req = urllib.request.Request(  # noqa: S310
        url,
        headers={
            "User-Agent": f"{PRODUCT_NAME} uls:sync (+{PRODUCT_URL})",
            "Accept": "*/*",
            "Accept-Encoding": "identity",
        },
    )
    # Into a side file, renamed when complete: a download cut off midway is never taken for the
    # archive by the 12-hour reuse above, which made every retry that day fail on the same file.
    part = dest.with_name(dest.name + ".part")
    with urllib.request.urlopen(req, timeout=120) as resp, part.open("wb") as fh:  # noqa: S310
        shutil.copyfileobj(resp, fh, length=1 << 20)
    os.replace(part, dest)
    return dest


def _lines(zf: zipfile.ZipFile, name: str):
    """Yield the fields of each record of one member, streamed. Records are pipe-delimited and
    occasionally continue across a newline (a name with an embedded newline); a line that does
    not start with the record type is glued to the previous one."""
    member = next((n for n in zf.namelist() if n.upper() == name.upper()), None)
    if member is None:
        return
    rtype = name.split(".")[0].upper()
    buf = None
    with zf.open(member) as fh:
        for raw in fh:
            line = raw.decode("latin-1").rstrip("\r\n")
            if line.startswith(rtype + "|"):
                if buf is not None:
                    yield buf.split("|")
                buf = line
            elif buf is not None:
                buf += " " + line
        if buf is not None:
            yield buf.split("|")


def _flush_create(rows: list[UlsStaging]) -> None:
    if rows:
        UlsStaging.objects.bulk_create(rows, ignore_conflicts=True)
        rows.clear()


def _flush_update(rows: list[UlsStaging], fields: list[str]) -> None:
    """Fill `fields` on the rows staged from HD.dat, by upsert (INSERT ... ON CONFLICT DO
    UPDATE). bulk_update writes a CASE per row and was nine tenths of a weekly import, which ran
    past the job's 30 minutes. A record with no HD row is inserted without a
    callsign; stage() removes those, as bulk_update would never have written them."""
    if rows:
        UlsStaging.objects.bulk_create(
            rows, update_conflicts=True, update_fields=fields, unique_fields=["usi"]
        )
        rows.clear()


def stage(zip_path: Path) -> dict:
    """Load one archive into UlsStaging (emptied first). Returns counts."""
    UlsStaging.objects.all().delete()
    counts = {"hd": 0, "am": 0, "en": 0}
    with zipfile.ZipFile(zip_path) as zf:
        rows: list[UlsStaging] = []
        for f in _lines(zf, "HD.dat"):
            if len(f) < 9 or not f[4].strip():
                continue
            rows.append(
                UlsStaging(
                    usi=f[1].strip()[:12],
                    callsign=f[4].strip().upper()[:12],
                    status_code=f[5].strip()[:2],
                    grant_date=_date(f[7]),
                    expiry_date=_date(f[8]),
                )
            )
            counts["hd"] += 1
            if len(rows) >= BATCH:
                _flush_create(rows)
        _flush_create(rows)

        pending: list[UlsStaging] = []
        for f in _lines(zf, "AM.dat"):
            if len(f) < 6:
                continue
            pending.append(UlsStaging(usi=f[1].strip()[:12], class_code=f[5].strip()[:2]))
            counts["am"] += 1
            if len(pending) >= BATCH:
                _flush_update(pending, ["class_code"])
        _flush_update(pending, ["class_code"])

        en_fields = [
            "entity_name",
            "first_name",
            "middle_initial",
            "last_name",
            "frn",
            "applicant_type",
        ]
        for f in _lines(zf, "EN.dat"):
            if len(f) < 11 or f[5].strip() != "L":  # the licensee entity only
                continue
            pending.append(
                UlsStaging(
                    usi=f[1].strip()[:12],
                    entity_name=f[7].strip()[:160],
                    first_name=f[8].strip()[:80],
                    # EN10, the middle initial: FR-4 wants the licensee's first, middle and
                    # last name, and "MARY L WEST" loses the L without it.
                    middle_initial=f[9].strip()[:2],
                    last_name=f[10].strip()[:80],
                    frn=(f[22].strip()[:20] if len(f) > 22 else ""),
                    # EN24, the applicant type: what kind of licensee holds the callsign.
                    applicant_type=(f[23].strip().upper()[:2] if len(f) > 23 else ""),
                )
            )
            counts["en"] += 1
            if len(pending) >= BATCH:
                _flush_update(pending, en_fields)
        _flush_update(pending, en_fields)
    UlsStaging.objects.filter(callsign="").delete()  # AM or EN records with no HD record
    return counts


def _rank(status_code: str, grant) -> tuple:
    """Active first, then the most recent grant."""
    return (0 if status_code == "A" else 1, -(grant.toordinal() if grant else 0))


STAGED_FIELDS = (
    "usi",
    "callsign",
    "status_code",
    "grant_date",
    "expiry_date",
    "class_code",
    "entity_name",
    "first_name",
    "middle_initial",
    "last_name",
    "frn",
    "applicant_type",
)


def _staged_slices(size: int = 5000):
    """Walk the staging table in slices, each one read in full before it is handed over.

    **Nothing may hold a read cursor open while the winners are written.** SQLite refuses a
    write on a connection whose own read statement is still stepping, and this database opens
    its transactions in IMMEDIATE mode, so streaming the staging table with `.iterator()` and
    writing inside that loop raised *database is locked* thirty-three minutes into the weekly
    import. No other process was involved: the import was blocking itself, which
    is why the busy timeout could not help and why the smaller daily files never showed it.

    The walk is by key rather than by offset, so it stays honest however large the table is.
    """
    from django.db.models import Q

    last_call, last_usi = "", ""
    while True:
        after = Q(callsign__gt=last_call) | Q(callsign=last_call, usi__gt=last_usi)
        rows = list(
            UlsStaging.objects.filter(after)
            .order_by("callsign", "usi")
            .values_list(*STAGED_FIELDS)[:size]
        )
        if not rows:
            return
        yield rows
        last_usi, last_call = rows[-1][0], rows[-1][1]


def _winners():
    """Yield the winning staging row per callsign: the active record, else the latest grant.
    One ordered pass over the staging table, a slice at a time, so memory holds one slice and
    no cursor is open when the caller writes."""
    current = None
    best = None
    for rows in _staged_slices():
        for row in rows:
            call = row[1]
            if call != current:
                if best is not None:
                    yield best
                current, best = call, row
            elif _rank(row[2], row[3]) < _rank(best[2], best[3]):
                best = row
    if best is not None:
        yield best


def apply_staging(now=None) -> dict:
    """Write the winners into UlsLicense in short transactions. Returns counts and the
    callsigns touched."""
    now = now or timezone.now()
    written = 0
    touched: set[str] = set()
    fields = [
        "licensee_name",
        "first_name",
        "middle_initial",
        "last_name",
        "operator_class",
        "applicant_type",
        "status",
        "grant_date",
        "expiry_date",
        "frn",
        "updated",
    ]

    def flush(objs):
        nonlocal written
        if not objs:
            return
        with transaction.atomic():
            UlsLicense.objects.bulk_create(
                objs, update_conflicts=True, update_fields=fields, unique_fields=["callsign"]
            )
        written += len(objs)
        objs.clear()

    objs: list[UlsLicense] = []
    for (
        _usi,
        call,
        status_code,
        grant,
        expiry,
        class_code,
        entity_name,
        first,
        middle,
        last,
        frn,
        applicant_type,
    ) in _winners():
        name = entity_name or " ".join(p for p in (first, last) if p)
        objs.append(
            UlsLicense(
                callsign=call,
                licensee_name=name[:160],
                first_name=first,
                middle_initial=middle,
                last_name=last,
                operator_class=CLASS.get(class_code, ""),
                applicant_type=applicant_type,
                status=STATUS.get(status_code, status_code.lower() or "unknown"),
                grant_date=grant,
                expiry_date=expiry,
                frn=frn,
                updated=now,
            )
        )
        touched.add(call)
        if len(objs) >= BATCH:
            flush(objs)
    flush(objs)
    UlsStaging.objects.all().delete()
    return {"written": written, "touched": touched}


def refresh_members(callsigns: set[str] | None = None) -> int:
    """Refresh every member's license from the table (all, or only the callsigns touched).

    Driven by the member's callsign rather than by the license rows, so an account whose
    callsign was set outside the profile form, the first sysadmin or an import, is given a
    license on the next run instead of reading "none on file" for ever.
    """
    from apps.accounts.models import User

    from .services import refresh_license_from_local_table

    qs: Iterable[User] = User.objects.exclude(callsign="")
    if callsigns is not None:
        # Matched here rather than as callsign IN (...): a full file touches more callsigns than
        # SQLite's 32,766 parameters, and members are few.
        wanted = {c.upper() for c in callsigns}
        qs = [user for user in qs if user.callsign in wanted]
    n = 0
    for user in qs:
        refresh_license_from_local_table(user)
        n += 1
    return n


# The weekly amateur file lists well over a million licenses; a tenth of that is not a real file.
MIN_WEEKLY_LICENSES = 100_000


def _has(path: Path, name: str) -> bool:
    with zipfile.ZipFile(path) as zf:
        return any(n.upper() == name.upper() for n in zf.namelist())


def run(now=None, *, full: bool | None = None, file: str | None = None) -> dict:
    """The job body. `full` forces the weekly file; None chooses: full when the table is empty or
    the day after the FCC's Sunday build, daily otherwise. `file` imports a local archive instead
    of downloading (tests, rehearsals)."""
    now = now or timezone.now()
    workdir = Path(getattr(settings, "VAR_DIR", tempfile.gettempdir())) / "uls"
    if file:
        path, kind = Path(file), "file"
    else:
        if full is None:
            from apps.ops.models import JobRun

            weekly_done = JobRun.objects.filter(
                name="uls:sync", outcome="ok", detail__source="weekly"
            ).exists()
            full = (
                not weekly_done or now.weekday() == 0
            )  # Monday: Sunday's file; or never completed
        if full:
            path, kind = download(WEEKLY_URL, workdir / "l_amat.zip"), "weekly"
        else:
            day = (now - dt.timedelta(days=1)).strftime("%a").lower()
            path, kind = (
                download(DAILY_URL.format(day=day), workdir / f"l_am_{day}.zip"),
                f"daily:{day}",
            )
    counts = stage(path)
    # A weekly file far short of the licenses there are, or a daily one with no HD.dat, is broken
    # or in a changed format. Recorded as a good run it would stop licenses refreshing, and
    # satisfy the weekly-overdue check, with nothing said; failing, the job's alarm goes off.
    if kind == "weekly" and counts["hd"] < MIN_WEEKLY_LICENSES:
        bad = f"the weekly file has {counts['hd']} licenses; at least {MIN_WEEKLY_LICENSES} are expected"
    elif kind.startswith("daily") and not _has(path, "HD.dat"):
        bad = "the daily file has no HD.dat"
    else:
        bad = ""
    if bad:
        path.unlink(missing_ok=True)  # fetched again on the retry
        raise ValueError(f"FCC file refused: {bad}")
    applied = apply_staging(now)
    refreshed = refresh_members(None if kind == "weekly" else applied["touched"])
    if not file:
        try:
            path.unlink()
        except OSError:
            pass
    return {
        "source": kind,
        **counts,
        "written": applied["written"],
        "members_refreshed": refreshed,
        "table": UlsLicense.objects.count(),
    }
