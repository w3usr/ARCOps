"""Officer and sysadmin pages for credentials: the shared password (FR-32, FR-34), access
rosters (FR-31, FR-84), signed-agreement PDFs (FR-23), and revocation (FR-29)."""

from __future__ import annotations

import datetime as dt

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.db.models.functions import Lower
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from apps.accounts.models import User
from apps.ops import when
from apps.ops.audit import record
from apps.ops.config import setting
from apps.ops.tables import chosen, csv_writer, export_url, sorted_columns, summary
from apps.ops.templatetags.labels import phone

from .models import CredentialType, SharedSecret, SignedAgreement
from .services import (
    PDF_RENDER_VERSION,
    revoke,
    rotate_shared_secret,
    store_agreement_pdf,
)


@login_required
def password_manage(request):
    """FR-32: set or rotate the shared computer password from a page."""
    if not request.user.may("rotate_shared_secret"):
        raise Http404
    current = SharedSecret.objects.filter(name="computer_account").first()
    if request.method == "POST":
        pw = request.POST.get("password", "")
        confirm = request.POST.get("password2", "")
        eff = parse_date(request.POST.get("effective_date", "") or "") or timezone.now().date()
        if len(pw) < 8 or pw != confirm:
            messages.error(request, "Type the new password twice, at least eight characters.")
        else:
            try:
                result = rotate_shared_secret(request.user, pw, eff)
            except RuntimeError as exc:
                messages.error(request, str(exc))
                return redirect("password_manage")
            messages.success(
                request,
                f"Password set, effective {when.day(eff)}. {result['notified']} member(s) with current computer access told; "
                f"{len(result['former'])} former viewer(s) without access listed in your messages.",
            )
            return redirect("password_manage")
    return render(request, "credentials/password_manage.html", {"current": current})


# Who holds access, one row per approved agreement, as the CSV lays it out. Every column on the
# screen sorts and every column narrows, in the words the members directory uses, because a reader who has learned one table
# has learned this one.
ROSTER_COLUMNS = [
    {"key": "credential", "label": "Credential"},
    {"key": "first", "label": "First"},
    {"key": "last", "label": "Last"},
    {"key": "callsign", "label": "Callsign"},
    {"key": "category", "label": "Category"},
    {"key": "institution_email", "label": "Institution email"},
    {"key": "personal_email", "label": "Personal email"},
    {"key": "phone", "label": "Phone"},
    {"key": "approved", "label": "Approved"},
    {"key": "approver", "label": "Approver"},
    {"key": "expires", "label": "Expires"},
    {"key": "status", "label": "Status"},
]
# The screen folds four of them under another, so that the table fits a laptop with Revoke in
# view: the personal address and phone under Contact (the institution address, which it sorts
# by), the approver under Approved, the status under Expires (the Status filter still narrows
# by it). A folded column does not sort; the CSV keeps each as its own.
FOLDED = {"personal_email", "phone", "approver", "status"}
SCREEN_COLUMNS = [
    dict(c, label="Contact") if c["key"] == "institution_email" else c
    for c in ROSTER_COLUMNS
    if c["key"] not in FOLDED
]

# Whether the credential still holds. The roster opens on **Active**, the way the members list
# opens on Not archived: a roster nobody has narrowed should answer "who holds access", which is
# what FR-31 asks of it, so the panel says what it is doing rather than quietly leaving rows out.
STATUS_CHOICES = [("active", "Active"), ("expired", "Expired")]

# How long until expiry, in the buckets the panel offers. Ticking none is every row.
EXPIRY_BUCKETS = [
    ("30", "Within 30 days"),
    ("60", "31 to 60 days"),
    ("90", "61 to 90 days"),
    ("later", "More than 90 days"),
    ("none", "No expiry date"),
]


def _bucket(days: int | None) -> str:
    if days is None:
        return "none"
    if days <= 30:
        return "30"
    if days <= 60:
        return "60"
    if days <= 90:
        return "90"
    return "later"


@login_required
def access_rosters(request):
    """FR-31, FR-84: who holds station and computer access, with expiry; sortable, filterable, CSV."""
    if not request.user.may("view_reports"):
        raise Http404
    # Addresses and phones are a member record's, not a report's (FR-87): a level that may read
    # reports but not records gets the roster without them.
    contacts = request.user.may("view_member_records")
    today = timezone.now().date()
    q = request.GET.get("q", "").strip()
    picked = chosen(request, "credential", "category", "approver", "expiring")

    picked["status"] = request.GET.getlist("status") or ["active"]
    qs = (
        SignedAgreement.objects.filter(
            state__in=[SignedAgreement.State.APPROVED, SignedAgreement.State.EXPIRED],
            # Who holds access now (FR-31): an account closed, suspended, archived or deleted
            # holds none, whatever its agreement says (FR-118)
            user__in=User.objects.with_access(),
        )
        .select_related("user", "credential", "approver", "template")
        .prefetch_related("user__addresses")
    )
    if q:
        qs = qs.filter(
            Q(user__first_name__icontains=q)
            | Q(user__last_name__icontains=q)
            | Q(user__preferred_name__icontains=q)
            | Q(user__callsign__icontains=q)
        ).distinct()
    if picked["credential"]:
        qs = qs.filter(credential__key__in=picked["credential"])
    if picked["category"]:
        qs = qs.filter(user__category__in=picked["category"])
    if picked["approver"]:
        qs = qs.filter(approver__public_id__in=picked["approver"])

    def address(user, kind: str) -> str:
        # Prefetched, so this walks a list rather than running a query per row.
        held = [a.address for a in user.addresses.all() if a.kind == kind]
        return held[0] if held else ""

    rows = [
        {
            "a": a,
            "days": (a.expires_on - today).days if a.expires_on else None,
            "status": "expired" if a.state == SignedAgreement.State.EXPIRED else "active",
            "institution_email": address(a.user, "institution"),
            "personal_email": address(a.user, "personal"),
        }
        for a in qs
    ]
    rows = [r for r in rows if r["status"] in set(picked["status"])]
    wanted = set(picked["expiring"])
    if wanted:
        rows = [r for r in rows if _bucket(r["days"]) in wanted]

    def text(value) -> str:
        return (value or "").strip().lower()

    def settled(fn):
        # Every sort ends the same way, so reversing a column truly reverses the page.
        return lambda r: (
            *fn(r),
            text(r["a"].user.last_name),
            text(r["a"].user.first_name),
            r["a"].pk,
        )

    keys = {
        "credential": settled(lambda r: (text(r["a"].credential.label),)),
        "first": settled(lambda r: (text(r["a"].user.first_name),)),
        "last": settled(lambda r: (text(r["a"].user.last_name),)),
        "callsign": settled(lambda r: (not r["a"].user.callsign, text(r["a"].user.callsign))),
        "category": settled(lambda r: (text(r["a"].user.category),)),
        "approved": settled(
            lambda r: (r["a"].approved_at is None, r["a"].approved_at or dt.datetime.min)
        ),
        "approver": settled(
            lambda r: (text(r["a"].approver.last_name if r["a"].approver else ""),)
        ),
        "expires": settled(lambda r: (r["a"].expires_on is None, r["a"].expires_on or dt.date.max)),
        "institution_email": settled(
            lambda r: (not r["institution_email"], text(r["institution_email"]))
        ),
        "personal_email": settled(lambda r: (not r["personal_email"], text(r["personal_email"]))),
        "phone": settled(lambda r: (not r["a"].user.cell_phone, text(r["a"].user.cell_phone))),
        "status": settled(lambda r: (r["status"],)),
    }
    screen = [c for c in SCREEN_COLUMNS if contacts or c["key"] != "institution_email"]
    sort, descending, columns = sorted_columns(request, screen, keys, "last")
    rows.sort(key=keys[sort], reverse=descending)

    if request.GET.get("format") == "csv":
        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = 'attachment; filename="access-rosters.csv"'
        w = csv_writer(resp)
        w.writerow(
            [
                "credential",
                "last_name",
                "first_name",
                "callsign",
                "category",
                *(["institution_email", "personal_email", "phone"] if contacts else []),
                "approved_on",
                "approver",
                "expires_on",
                "status",
            ]
        )
        for r in rows:
            a = r["a"]
            w.writerow(
                [
                    a.credential.label,
                    a.user.last_name,
                    a.user.first_name,
                    a.user.callsign,
                    a.user.category,
                    *(
                        [r["institution_email"], r["personal_email"], phone(a.user.cell_phone)]
                        if contacts
                        else []
                    ),
                    a.approved_at.date().isoformat() if a.approved_at else "",
                    a.approver.full_name if a.approver else "",
                    a.expires_on.isoformat() if a.expires_on else "",
                    r["status"],
                ]
            )
        # The export is what is on the screen: it follows the search, every filter and the sort.
        record(
            request.user,
            "report.access_rosters_exported",
            # FR-87's rule: an export that carries contact details says so in the record.
            after={
                "rows": len(rows),
                "narrowed": bool(q or any(picked.values())),
                "contacts": contacts,
            },
        )
        return resp

    credential_choices = [
        (c.key, c.label)
        for c in CredentialType.objects.filter(established_by="agreement").order_by("label")
    ]
    category_choices = [
        (c["key"], c.get("label", c["key"])) for c in (setting("member_categories", []) or [])
    ]
    approver_choices = sorted(
        {(str(a.approver.public_id), a.approver.short_name) for a in qs if a.approver},
        key=lambda pair: pair[1].lower(),
    )
    return render(
        request,
        "credentials/access_rosters.html",
        {
            "rows": rows,
            "contacts": contacts,
            "today": today,
            "q": q,
            "chosen": picked,
            "columns": columns,
            "sort": sort,
            "dir": "desc" if descending else "asc",
            "credential_choices": credential_choices,
            "category_choices": category_choices,
            "approver_choices": approver_choices,
            "expiry_choices": EXPIRY_BUCKETS,
            "status_choices": STATUS_CHOICES,
            "summaries": {
                "credential": summary(credential_choices, picked["credential"], "credential"),
                "category": summary(category_choices, picked["category"], "category"),
                "approver": summary(approver_choices, picked["approver"], "approver"),
                "expiring": summary(EXPIRY_BUCKETS, picked["expiring"], "expiry"),
                "status": summary(STATUS_CHOICES, picked["status"], "status"),
            },
            "narrowed": bool(
                q
                or picked["credential"]
                or picked["category"]
                or picked["approver"]
                or picked["expiring"]
                or picked["status"] != ["active"]
            ),
            "csv_url": export_url(request),
        },
    )


@login_required
def agreement_pdf(request, pk):
    """FR-23: the signer and the approvers can download the signed agreement as a tagged PDF."""
    a = get_object_or_404(SignedAgreement, pk=pk)
    if a.user != request.user and not request.user.may("approve_agreements"):
        raise Http404
    # The stored file states a standing, so it is rebuilt when a decision is newer than it.
    # Rebuilding here rather than on every decision keeps the nightly expiry job from rendering
    # a document per lapsed agreement, and still hands nobody a stale one.
    latest = a.decisions.order_by("-at").first()
    stale = (latest and (a.pdf_built_at is None or latest.at > a.pdf_built_at)) or (
        a.pdf_render_version < PDF_RENDER_VERSION
    )
    if not a.pdf or stale:
        store_agreement_pdf(a)
        a.refresh_from_db()
    record(request.user, "agreement.pdf_downloaded", a)
    return FileResponse(
        a.pdf.open("rb"),
        content_type="application/pdf",
        as_attachment=True,
        filename=a.pdf.name.rsplit("/", 1)[-1],
    )


@login_required
@require_POST
def agreement_revoke(request, pk):
    """FR-29: an approver revokes an approval with a reason."""
    if not request.user.may("approve_agreements"):
        raise Http404
    a = get_object_or_404(SignedAgreement, pk=pk, state=SignedAgreement.State.APPROVED)
    reason = request.POST.get("reason", "").strip()
    if not reason:
        messages.error(request, "A revocation needs a reason; the member is told it.")
    else:
        revoke(request.user, a, reason[:500])
        messages.success(request, f"Revoked; {a.user.short_name} has been told.")
    return redirect(request.POST.get("next") or "access_rosters")


def _member_roster_rows(users):
    today = timezone.now().date()
    approved = SignedAgreement.objects.filter(
        state=SignedAgreement.State.APPROVED, user__in=users
    ).select_related("credential")
    creds: dict[int, list[str]] = {}
    for a in approved:
        creds.setdefault(a.user_id, []).append(
            f"{a.credential.label} to {a.expires_on:%Y-%m-%d}"
            if a.expires_on
            else a.credential.label
        )
    rows = []
    for u in users:
        lic = getattr(u, "license", None)
        rows.append(
            {
                "u": u,
                "credentials": creds.get(u.pk, []),
                "lic": lic,
                "graduated": _graduation_passed(u, today),
            }
        )
    return rows


def _graduation_passed(u, today) -> bool:
    if u.category != "student" or not u.graduation_year:
        return False
    sem_end = {"spring": (5, 31), "summer": (8, 15), "fall": (12, 31)}.get(
        (u.graduation_semester or "spring").lower(), (5, 31)
    )
    return dt.date(int(u.graduation_year), *sem_end) < today


@login_required
def member_roster(request):
    """FR-87: the officers' roster with credentials, graduation, and last sign-in; the past-
    graduation filter; contact details only through the separate, audited export."""
    if not request.user.may("view_reports"):
        raise Http404
    users = (
        User.objects.with_access()
        .select_related("license", "joined_via")
        .prefetch_related("addresses", "groups")
        .order_by(Lower("last_name"), Lower("first_name"))
    )
    rows = _member_roster_rows(list(users))
    if request.GET.get("graduated") == "1":
        rows = [r for r in rows if r["graduated"]]
    if request.GET.get("format") == "csv":
        contacts = request.GET.get("contacts") == "1"
        if contacts and not request.user.may("view_member_records"):
            raise Http404  # contact details are a member record's, not a report's (FR-87)
        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = (
            f'attachment; filename="members{"-contacts" if contacts else ""}.csv"'
        )
        w = csv_writer(resp)
        head = [
            "last_name",
            "first_name",
            "callsign",
            "class",
            "license_expires",
            "category",
            "positions",
            "student_level",
            "graduation",
            "access",
            "credentials",
            "last_sign_in",
        ]
        if contacts:
            head += ["addresses", "cell_phone"]
        w.writerow(head)
        for r in rows:
            u, lic = r["u"], r["lic"]
            line = [
                u.last_name,
                u.first_name,
                u.callsign,
                lic.effective_class if lic else "",
                lic.effective_expiry.isoformat() if lic and lic.effective_expiry else "",
                u.category,
                "; ".join(u.club_positions or []),
                u.student_level or "",
                f"{u.graduation_semester or ''} {u.graduation_year or ''}".strip(),
                ", ".join(g.name for g in u.groups.all()) or "none",
                "; ".join(r["credentials"]),
                u.last_login.isoformat() if u.last_login else "",
            ]
            if contacts:
                line += [
                    " ".join(a.address for a in u.addresses.all()),
                    u.cell_phone,
                ]
            w.writerow(line)
        record(
            request.user,
            "report.member_roster_exported",
            after={"rows": len(rows), "contacts": contacts},
        )
        return resp
    return render(
        request,
        "accounts/roster.html",
        {"rows": rows, "graduated": request.GET.get("graduated") == "1"},
    )
