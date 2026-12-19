"""
The member directory (FR-13) and the per-member page where accounts are managed (FR-6, FR-7,
§2.1 to §2.3) without the Django admin.

Who sees what: every member sees the directory as short names and callsigns (FR-67). Officers
and sysadmins see full names, contact details, and each member's standing. Sysadmins edit the
privilege fields (category, access level, club position, minor flag, and the name when it was not
taken from the FCC record), issue a one-time temporary password, and close an account. Officers
set club position (§2.3) and nothing else on another account.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.cache import add_never_cache_headers
from django.utils.dateparse import parse_date
from django.utils.html import format_html
from django.views.decorators.http import require_http_methods

from apps.credentials.models import LicenseRecord, SignedAgreement, UlsLicense
from apps.credentials.services import (
    apply_override,
    ladder,
    lift_override,
    refresh_license_from_local_table,
)
from apps.ops import when
from apps.ops.audit import record
from apps.ops.config import institution_domains, setting
from apps.ops.groups import may_issue_temporary_password, may_set_access, within_minor_levels
from apps.ops.tables import csv_writer, sorted_columns, summary

from . import addresses, entry, views_addresses
from .account import AccountForm, may_manage, profile_rows, readonly_rows, save_account
from .guardian import convert_to_adult, guardians_of, link_guardian, unlink_guardian
from .models import Guardianship, User
from .services import (
    ArchiveRefused,
    DeletionRefused,
    archive_member,
    close_account,
    delete_account,
    deletion_effects,
    issue_temporary_password,
    readmit,
    restore_member,
    suspend,
)

# The classes the ladder does not hold: a station the FCC gives no operator class, and no
# license at all. The key narrows the directory; the letter is what the Class column shows.
#
# Only "No license" is offered as a filter, since a station holding a member account is a test
# case. The club, RACES and military-recreation keys still narrow the list for anyone who asks
# for them, and the Class column still shows C, R and M.
STATION_CHOICES = (("none", "No license"),)
STATION_FILTERS = {"club": "C", "races": "R", "military": "M", "none": "U"}


def _position_text(user, labels: dict) -> str:
    """The offices a member holds, in the club's own order, for sorting and for a CSV cell."""
    held = set(user.club_positions or [])
    return ", ".join(label for key, label in labels.items() if key in held)


def _security(user) -> dict:
    """What the Security card says about this account: the keys it holds, whether the second
    step is on, and whether the club requires it (§2.6)."""
    from allauth.mfa.models import Authenticator

    from . import mfa

    return {
        "keys": Authenticator.objects.filter(user=user, type=Authenticator.Type.WEBAUTHN).count(),
        "factor": mfa.has_factor(user),
        # A requirement makes it on only once there is something to answer with: until then
        # sign-in asks for the password alone, and the page says so beside the deadline.
        "on": user.two_factor_enabled or (mfa.is_required(user) and mfa.has_factor(user)),
        "required": mfa.is_required(user),
        "deadline": mfa.deadline(user),
    }


def _standing(user) -> dict:
    """What an officer needs at a glance: license and agreements."""
    lic = LicenseRecord.objects.filter(user=user).first()
    if lic and user.pending_uls_name and not lic.has_override:
        lic = None  # FR-16: until "Is this you?" is answered the callsign is not their license
    agreements = (
        SignedAgreement.objects.filter(user=user)
        .select_related("template", "approver")
        .order_by("template__title", "-id")
    )
    latest: dict[int | None, SignedAgreement] = {}
    for a in agreements:
        latest.setdefault(a.template_id, a)
    # FR-103: inside the window the expiry notices use (FR-17's 90 days for a license, the
    # agreement notice setting for an agreement), the profile says how long is left in words.
    today = timezone.now().date()  # the same day the notice jobs count from
    if lic:
        expiry = lic.effective_expiry
        days_left = (expiry - today).days if expiry else None
        if days_left is not None and not 0 <= days_left <= 90:
            days_left = None
        lic.days_left = days_left  # type: ignore[attr-defined]  # for the page; not stored
    notice_days = int(setting("defaults.agreement_expiry_notice_days", 30))
    for a in latest.values():
        approved = a.state == SignedAgreement.State.APPROVED
        days = (a.expires_on - today).days if approved and a.expires_on else None
        in_window = days is not None and 0 <= days <= notice_days
        a.days_left = days if in_window else None  # type: ignore[attr-defined]  # for the page
    return {"license": lic, "agreements": list(latest.values())}


# The directory's columns. `key` is what ?sort= carries, `full` marks the ones only an officer
# may see, and `sort` reads the value a reader actually sees, so a column sorts by what is in
# it rather than by the key stored behind it ("Community Member", not "community").
DIRECTORY_COLUMNS = [
    # A member reads the redacted name, and the surname as an initial in a column of its own,
    # because a roster is read by surname, and the list sorts by it by default.
    {"key": "name", "label": "Name", "show": "member"},
    {"key": "last", "label": "Last", "show": "member"},
    # An officer reads one Name column: the name the club calls them and their surname, linking
    # to the profile, with the address under it, sorted by surname: a compact table, email and
    # phone as text, one link per row. Preferred, Email, Phone and the
    # Archived column went: the preferred name is in the name, the address under it, the phone
    # on the profile, and an archived record carries a badge beside its status.
    {"key": "fullname", "label": "Name", "show": "full"},
    {"key": "callsign", "label": "Callsign", "show": "all"},
    {"key": "class", "label": "Class", "show": "all"},
    {"key": "category", "label": "Category", "show": "full"},
    {"key": "position", "label": "Positions", "show": "all"},
    {"key": "status", "label": "Status", "show": "full"},
    {"key": "access", "label": "Permission level", "show": "full"},
]


def _shows(column: dict, full: bool) -> bool:
    """Whether this reader gets this column: everyone, a member only, or officers and above."""
    if column["show"] == "all":
        return True
    if column["show"] == "member":
        return not full
    return full


def _sort_keys(positions: dict, cats: dict):
    """One key function per column, over the displayed value.

    Sorting happens in Python rather than in SQL because three of these columns show a label
    the database does not hold: the category and position labels come from the club's
    configuration, and access is the groups an account is in. A club directory is tens of rows,
    or low hundreds; the honest sort is worth more here than the query.
    """

    def text(v) -> str:
        return (v or "").strip().lower()

    def settled(fn):
        """Every sort ends in the same tiebreaker, so no two rows ever compare equal.

        Without it the order among ties is whatever the database happened to return, which
        means reversing a column does not reverse the page and a reader watching two names
        swap places wonders what else moved.
        """
        return lambda m: (*fn(m), text(m.last_name), text(m.first_name), m.pk)

    ladder = [text(c) for c in (setting("license_ladder", []) or [])]
    return {key: settled(fn) for key, fn in _columns(text, positions, cats, ladder).items()}


# Below the ladder, in the order the rosters count them: the stations the FCC gives no
# operator class, then the accounts with no license at all.
STATION_ORDER = ["C", "R", "M"]


def _class_rank(m, ladder: list, text) -> int:
    cls = text(m.license_class)
    if cls in ladder:
        return ladder.index(cls)
    letter = m.license_letter
    if letter in STATION_ORDER:
        return len(ladder) + STATION_ORDER.index(letter)
    return len(ladder) + len(STATION_ORDER)


def _columns(text, positions: dict, cats: dict, ladder: list):
    return {
        "name": lambda m: (text(m.display_first), text(m.last_name)),
        "last": lambda m: (text(m.last_name), text(m.first_name)),
        "fullname": lambda m: (text(m.last_name), text(m.display_first)),
        # A blank is not a small callsign: no-callsign sorts after every callsign going up,
        # and before them coming down, rather than mixing in among the As.
        "callsign": lambda m: (not m.callsign, text(m.callsign)),
        # Up the ladder, not down the alphabet: Novice before Extra, because that is what the
        # class means. Sorting these as words would file Advanced above Technician. A club
        # station (C) holds no class at all, so it sorts after the ladder and ahead of the
        # accounts with no license.
        "class": lambda m: (_class_rank(m, ladder, text), text(m.license_class)),
        "category": lambda m: (text(cats.get(m.category, m.category)), text(m.last_name)),
        # Somebody holding two offices sorts by the first one the club lists, which is the one
        # the column reads first.
        "position": lambda m: (
            not m.club_positions,
            text(_position_text(m, positions)),
            text(m.last_name),
        ),
        # Down the list in the order the club reads it, rather than down the alphabet.
        "status": lambda m: (
            [k for k, _ in User.STATUSES].index(m.status),
            bool(m.archived_at),
            text(m.last_name),
        ),
        "access": lambda m: (text(m.access_label), text(m.last_name)),
    }


@login_required
def members(request):
    full = request.user.may("view_member_records")
    if not request.user.is_member:
        raise Http404  # FR-121: a Provisional member sees no directory
    q = request.GET.get("q", "").strip()
    # The directory is everyone the club has: active, provisional, closed and suspended alike,
    # because an account somebody could still use should never be off the list. Two things are
    # put away rather than listed. An **archived** record is asked
    # for by name and read by whoever may read the archive (FR-125); a **deleted** row survives
    # only so past rosters keep their shape, holds no name or address, and is a sysadmin's.
    may_see_archive = request.user.may("view_archive")
    may_see_deleted = request.user.may("delete_accounts")
    # Every filter takes a set: "show me the officers and the advisors" is a question somebody
    # asks, and a drop-down that holds one answer cannot take it.
    # Nothing ticked means no narrowing at all, so an old single-value link still works.
    statuses = set(request.GET.getlist("status")) if full else set()
    statuses &= {k for k, _ in User.STATUSES}
    if not may_see_deleted:
        statuses.discard("deleted")
    # The archive is a **flag**, not a status, so it has a column and a filter of its own. Unasked, the list is the live one: an archived record is put away,
    # and a deleted row survives only so past rosters keep their shape (FR-125, FR-118).
    archived = set(request.GET.getlist("archived")) if full and may_see_archive else set()
    archived &= {"yes", "no"}
    if archived == {"yes"}:
        where = Q(archived_at__isnull=False)
    elif archived == {"yes", "no"}:
        where = Q()
    else:
        where = Q(archived_at__isnull=True)
    if "deleted" not in statuses:
        where &= Q(deleted_at__isnull=True)
    current = User.objects.filter(where)
    users = (
        # the directory shows every address an officer may write to, so they come in one query
        current.select_related("license").prefetch_related("addresses", "groups")
        if full
        # Who a member sees: everybody the club counts as one, which is everybody who may read
        # the directory. A sysadmin holds every capability through the account flag rather than
        # through a group, so asking the groups alone left them off the club's own roster.
        else current.filter(
            Q(groups__permissions__codename="view_directory") | Q(is_superuser=True)
        )
        .distinct()
        .select_related("license")
    )
    if q:
        # A member finds others only by what they see of them, the short name (FR-67):
        # the preferred name, or the first name where there is none, and the callsign. A surname or a first name kept behind a preferred one is an officer's search.
        cond = (
            Q(preferred_name__icontains=q)
            | Q(preferred_name="", first_name__icontains=q)
            | Q(callsign__icontains=q)
        )
        if full:
            cond |= (
                Q(first_name__icontains=q)
                | Q(last_name__icontains=q)
                | Q(addresses__address__icontains=q)
            )
        users = users.filter(cond).distinct()

    positions = {p["key"]: p["label"] for p in (setting("club_positions", []) or [])}
    cats = {c["key"]: c["label"] for c in (setting("member_categories", []) or [])}

    # Who still needs an institution address proved before station or computer access can be
    # approved (FR-27), for whoever may confirm one (FR-126).
    may_filter_institution = (
        full and request.user.may("manage_member_addresses") and bool(institution_domains())
    )

    # Narrowing. Category and access are an officer's to filter by, because they are an
    # officer's to see; position is on the page for everyone.
    chosen = {
        "category": set(request.GET.getlist("category")) if full else set(),
        "position": set(request.GET.getlist("position")),
        # The class is on the page for everyone, so everyone can narrow by it.
        "license": {v.strip().lower() for v in request.GET.getlist("license")},
        "access": set(request.GET.getlist("access")) if full else set(),
        "status": statuses,
        "archived": archived,
        "institution": set(request.GET.getlist("institution")) & {"proved", "unproved"}
        if may_filter_institution
        else set(),
    }
    if chosen["category"]:
        users = users.filter(category__in=chosen["category"])
    if "yes" in archived or "deleted" in statuses:
        # Reading an archived or deleted record is recorded, as it was when the archive was a
        # page of its own (FR-125).
        record(request.user, "archive.viewed", None, after={"search": q} if q else None)
    rows = list(users)
    if chosen["position"]:
        # Positions are a list on the account, so this narrowing happens here with the other
        # row-by-row ones: SQLite has no containment test for JSON, and a roster is tens of rows.
        want = chosen["position"]
        rows = [m for m in rows if want & set(m.club_positions or [])]
    if statuses:
        rows = [m for m in rows if m.status in statuses]
    if chosen["license"]:
        want = chosen["license"]
        rows = [
            m
            for m in rows
            if {STATION_FILTERS.get(w, "") for w in want} & {m.license_letter}
            or m.license_class.lower() in want
        ]
    if chosen["access"]:
        want = chosen["access"]
        rows = [
            m
            for m in rows
            if ("sysadmin" in want and m.is_superuser)
            or ("none" in want and not m.is_superuser and not m.groups.all())
            or any(g.name in want for g in m.groups.all())
        ]

    if chosen["institution"]:
        rows = [
            m
            for m in rows
            if ("proved" if _institution_proved(m) else "unproved") in chosen["institution"]
        ]

    # Last name by default, at every level: the column is there for everyone now, and a club
    # roster is read by surname.
    keys = _sort_keys(positions, cats)
    sort, descending, columns = sorted_columns(
        request,
        [c for c in DIRECTORY_COLUMNS if _shows(c, full)],
        keys,
        "fullname" if full else "last",
    )
    rows.sort(key=keys[sort], reverse=descending)

    license_choices = [(c, c) for c in (setting("license_ladder", []) or [])]
    license_choices += list(STATION_CHOICES)
    # Nothing is ticked until somebody ticks it, as in every other panel: an empty filter is a
    # filter that is off, and a page that draws four ticked boxes under the words "Any status" says
    # two different things at once. The list this leaves is the same one: a deleted row is left out
    # until Deleted is ticked, because it holds no name and survives only so past rosters keep their
    # shape.
    status_ticked = statuses
    status_choices = [(k, label) for k, label in User.STATUSES if k != "deleted"]
    if may_see_deleted:
        status_choices.append(("deleted", "Deleted"))
    archived_choices = [("no", "Not archived"), ("yes", "Archived")]
    archived_ticked = archived or {"no"}
    access_choices = [(g["key"], g["label"]) for g in (setting("access_groups", []) or [])]
    access_choices += [("sysadmin", "Sysadmin"), ("none", "No access")]
    institution_choices = [("unproved", "Not proved"), ("proved", "Proved")]
    return render(
        request,
        "accounts/members.html",
        {
            "members": rows,
            # Whose profile this reader may edit, for each row's ⋮ menu.
            "editable": {m.pk for m in rows if full and may_manage(request.user, m)},
            "q": q,
            "full": full,
            "positions": positions,
            "categories": cats,
            "columns": columns,
            "sort": sort,
            "dir": "desc" if descending else "asc",
            "chosen": chosen,
            # What each panel's summary says, so a narrowed table says so without being opened:
            # "" while a filter narrows nothing, so it is not drawn as set.
            "summaries": {
                "category": summary(
                    sorted(cats.items(), key=lambda kv: kv[1]), chosen["category"], "category"
                ),
                "license": summary(license_choices, chosen["license"], "class"),
                "position": summary(
                    sorted(positions.items(), key=lambda kv: kv[1]), chosen["position"], "position"
                ),
                "status": summary(status_choices, status_ticked, "status"),
                "archived": summary(archived_choices, archived_ticked, "archive"),
                "access": summary(access_choices, chosen["access"], "permission level"),
                "institution": summary(
                    institution_choices, chosen["institution"], "institution address"
                ),
            },
            "category_choices": sorted(cats.items(), key=lambda kv: kv[1]),
            "license_choices": license_choices,
            "status_choices": status_choices,
            "archived_choices": archived_choices,
            "archived_ticked": archived_ticked,
            "may_see_archive": may_see_archive,
            # What the status panel shows ticked: what was asked for, and nothing when
            # nothing was. The query reads an empty set as no narrowing.
            "status_ticked": status_ticked,
            "position_choices": sorted(positions.items(), key=lambda kv: kv[1]),
            "access_choices": access_choices,
            "institution_choices": institution_choices,
            "may_filter_institution": may_filter_institution,
        },
    )


def _institution_proved(member) -> bool:
    """The test the Approvals queue applies, read from the addresses already fetched."""
    return any(
        a.kind == "institution" and a.confirmed and a.proof in views_addresses.PROVED
        for a in member.addresses.all()
    )


def _still_assigns_groups(form, actor, member) -> bool:
    """Whoever is editing keeps the capability that assigns capabilities. Without this, one save
    can leave a club with nobody able to give anyone access, and no way back but the shell."""
    if "groups" not in form.changed_data or member != actor or actor.is_superuser:
        return True  # a superuser cannot lose it, and nobody else's account is at stake here
    wanted = form.cleaned_data.get("groups") or []
    return any(g.permissions.filter(codename="assign_groups").exists() for g in wanted)


@login_required
def archive(request):
    """The archive is a filter on the members list now, not a page of its own.

    It held the same rows with fewer columns, which meant two places to keep in step and two
    places to look. The URL stays, because it is in the menu, in old links, and in the test
    plan.
    """
    if not request.user.may("view_archive"):
        raise Http404
    return redirect(f"{reverse('members')}?archived=yes")


def _preferences(user) -> dict:
    """What reaches this person: the controlled categories with their switches, the ones that
    are always sent, and the devices that have allowed browser notifications. The page shows it
    as text and the edit page as switches, from the one place."""
    from apps.comms.categories import CONTROLLED, MANDATORY

    prefs = {p.category: p for p in user.notification_preferences.all()}
    return {
        "notification_rows": [
            {
                "key": k,
                "label": label,
                "email": prefs[k].email if k in prefs else True,
                "push": prefs[k].push if k in prefs else True,
            }
            for k, label in CONTROLLED.items()
        ],
        "mandatory_labels": list(MANDATORY.values()),
        "push_subscriptions": user.push_subscriptions.order_by("-created"),
    }


def _member_or_404(request, pk):
    """The account this page is about, for a reader entitled to see it.

    Your own account is one of these pages: `/me/` redirects here, so a member who may read
    nobody else's record may always read their own.
    """
    member = get_object_or_404(User, pk=pk)
    if member == request.user:
        return member
    if not request.user.may("view_member_records"):
        raise Http404
    if member.is_archived and not request.user.may("view_archive"):
        raise Http404  # the archive is the advisor's to read, and so is a page within it
    return member


@login_required
def member_detail(request, pk):
    """A member's profile, read-only.

    Nothing here changes anything. A name in the directory opens this read-only view, with an
    Edit profile button for the people entitled to change it, so a profile can later be shown
    publicly and is hard to change by accident. Every form that was on this page is now on
    `member_edit`.
    """
    member = _member_or_404(request, pk)
    actor = request.user
    is_self = member == actor
    return render(
        request,
        "accounts/member_detail.html",
        {
            "member": member,
            # The heading calls them what they are called; these are the fields as stored,
            # the name among them, because with a callsign the name is the FCC's (FR-8).
            # FR-9's "set by" lines are for the member and whoever manages them.
            "rows": profile_rows(member, sources=is_self or may_manage(actor, member)),
            **(_preferences(member) if is_self else {}),
            "addresses": addresses.state(member),
            "standing": _standing(member),
            "guardian_links": list(guardians_of(member, active_only=False)),
            "wards": list(member.wards.filter(active=True).select_related("minor")),
            "can_edit": may_manage(actor, member) and not _minor_readonly(request, member),
            "is_self": is_self,
            "security": _security(member) if is_self else None,
            "no_access_because": _no_access_because(member),
        },
    )


def _no_access_because(member) -> str:
    """Why this account cannot be used, in words.

    Closed and suspended are two different states with two different ways back (§2.3), and
    whoever is about to let somebody in should be able to read which one they are undoing.
    """
    if member.has_access or member.deleted_at:
        return ""
    if member.suspended_at:
        who = member.suspended_by.short_name if member.suspended_by else "an officer"
        said = f": {member.suspended_reason}" if member.suspended_reason else ""
        return f"Suspended by {who} on {when.day(member.suspended_at)}{said}."
    if member.closure_requested_at:
        when_ = when.day(member.closure_requested_at)
        if member.closed_by:
            return f"Closed by {member.closed_by.short_name} on {when_}."
        return f"Closed at their own request on {when_}."
    return ""


def _may_readmit(actor, member) -> bool:
    """Who may let an account back in.

    A member who closed their own account is readmitted by an officer; one somebody suspended
    needs a faculty advisor, because letting them back in overturns another officer's decision:
    an officer can suspend, only an advisor can lift it.
    """
    if not may_set_access(actor, member):
        return False
    if member.status == "suspended":
        return actor.may("lift_suspension")
    return member.status == "closed"


def _minor_readonly(request, member) -> bool:
    """A member under 18 signs in read-only; a guardian acting for them does the editing
    (§2.4). The middleware refuses their POSTs; this keeps the page and the button away too."""
    return bool(
        member == request.user
        and member.under_18
        and getattr(request, "acting_guardian", None) is None
    )


@login_required
@require_http_methods(["GET", "POST"])
def member_edit(request, pk):
    """The same account with every control on it: the account fields, addresses, the license,
    guardians, access, archiving, and deletion. Reached from the profile page's Edit button."""
    member = _member_or_404(request, pk)
    actor = request.user
    if not may_manage(actor, member) or _minor_readonly(request, member):
        raise Http404
    temp_password = None
    form = AccountForm(instance=member, actor=actor)
    # Everyone may open their own page here, so these two are checked as well as reached:
    # nobody reviews their own entry (FR-121) or waives their own verification (FR-120).
    may_review = actor.may("view_member_records") and member != actor
    may_waive = member != actor and views_addresses.may_edit(actor, member)

    if request.method == "POST":
        action = request.POST.get("action", "save")
        if action == "save":
            form = AccountForm(request.POST, instance=member, actor=actor)
            if form.is_valid():
                keeps_the_keys = _still_assigns_groups(form, actor, member)
                if not keeps_the_keys:
                    form.add_error(
                        "groups",
                        "You cannot take away your own ability to decide who may do what.",
                    )
                else:
                    result = save_account(form, actor)
                    call = result["callsign"]
                    # Your own pending callsign is asked about by the standing "Is this you?"
                    # question; one warning about one fact.
                    if call and call["state"] == "pending" and member != actor:
                        messages.warning(
                            request,
                            format_html(
                                "The FCC records {} under the name {}, which is not the name on "
                                'this account. {} is asked "Is this you?" on their own profile; '
                                "until they answer, the callsign counts for nothing. "
                                '<a href="{}">Open their profile</a>.',
                                member.callsign,
                                call["uls_name"],
                                member.display_first,
                                reverse("member_detail", args=[member.pk]),
                            ),
                        )
                    elif call and call["state"] == "unverified":
                        messages.info(
                            request,
                            f"{member.callsign} is not in the FCC table yet; it is held as "
                            "unverified until the nightly import finds it.",
                        )
                    messages.success(request, "Saved.")
                    # Saving returns to the page that reads (docs/INTERFACE.md); the other
                    # actions on this page stay here, because they are usually done in a run.
                    return redirect("member_detail", pk=member.pk)
        elif handled := views_addresses.handle(request, member):
            return handled if handled is not True else redirect("member_edit", pk=member.pk)
        elif action == "license_lookup" and actor.may("override_license"):
            # FR-14: the nightly import refreshes every licensed member, so a lookup by hand is
            # for when somebody cannot wait for it, and only a sysadmin forces one. The
            # capability that governs the license record is the one that governs forcing its
            # refresh.
            if not member.callsign:
                messages.error(request, "This member has no callsign to look up.")
            else:
                found = UlsLicense.objects.filter(callsign=member.callsign.upper()).exists()
                lic = refresh_license_from_local_table(member)
                record(actor, "license.looked_up", member, after={"callsign": member.callsign})
                if found:
                    messages.success(
                        request,
                        f"{member.callsign}: {lic.operator_class or 'no class'}, {lic.status}"
                        + (f", expires {lic.expiry_date}" if lic.expiry_date else "")
                        + f" ({lic.licensee_name}).",
                    )
                else:
                    messages.warning(
                        request,
                        f"{member.callsign} is not in the local FCC table. The nightly import may "
                        "not have reached it yet; a sysadmin can set an override below.",
                    )
            return redirect("member_edit", pk=member.pk)
        elif action == "license_override" and actor.may("override_license"):  # FR-15, FR-20
            lic, _ = LicenseRecord.objects.get_or_create(
                user=member, defaults={"callsign": member.callsign}
            )
            if request.POST.get("lift"):
                lift_override(actor, lic)
                messages.success(request, "Override lifted; the FCC record applies.")
            elif not request.POST.get("override_reason", "").strip():
                messages.error(request, "An override needs a reason.")
            else:
                apply_override(
                    actor,
                    lic,
                    {
                        "override_class": request.POST.get("override_class", "")[:20],
                        "override_status": request.POST.get("override_status", "")[:20],
                        "override_expiry": parse_date(request.POST.get("override_expiry", "") or "")
                        or None,
                        "override_name": request.POST.get("override_name", "")[:120],
                        "override_country": request.POST.get("override_country", "")[:60],
                        "override_reason": request.POST.get("override_reason", "")[:500],
                    },
                )
                messages.success(
                    request,
                    "License override saved; it shows as such wherever the value appears and the nightly import leaves it alone.",
                )
            return redirect("member_edit", pk=pk)
        elif action == "convert_adult" and member.under_18 and actor.may("convert_minor_accounts"):
            if not within_minor_levels(member):  # its password never opens more than Member (332)
                messages.error(
                    request,
                    "This account holds a level above Member, which a member under 18 no longer "
                    "may. Set it to Member first, then convert it.",
                )
            else:
                temp_password = convert_to_adult(actor, member)
                messages.success(
                    request,
                    f"{member.display_first} now holds their own account; the guardians have been told. Pass on the temporary password below.",
                )
        elif (
            action == "link_guardian" and actor.may("edit_member_privileges") and member.under_18
        ):  # §2.4
            # Only an account that has confirmed the address, and only one: anyone can put an
            # address on their own account unconfirmed.
            held = list(
                User.objects.by_address(
                    request.POST.get("guardian_email", ""), confirmed_only=True
                )[:2]
            )
            g = held[0] if len(held) == 1 else None
            if g is None or g.under_18 or g == member:
                messages.error(
                    request,
                    "No adult account has confirmed that address. Guardians without an account join through the minor's invitation.",
                )
            else:
                link_guardian(actor, member, g, request.POST.get("relationship", "").strip()[:40])
                messages.success(request, f"{g.full_name} linked as guardian.")
        elif action == "unlink_guardian" and actor.may("edit_member_privileges"):
            link = get_object_or_404(
                Guardianship, pk=request.POST.get("link"), minor=member, active=True
            )
            if member.under_18 and member.guardianships.filter(active=True).count() == 1:
                messages.error(
                    request,
                    "A member under 18 keeps at least one guardian; link another first, or convert the account.",
                )
            else:
                unlink_guardian(actor, link)
                messages.success(request, f"{link.guardian.full_name} unlinked.")
        elif action == "delete" and actor.may("delete_accounts"):  # FR-118
            reason = request.POST.get("reason", "").strip()
            if request.POST.get("confirm") != "yes" or not reason:
                messages.error(request, "Deletion needs the confirmation ticked and a reason.")
                return redirect("member_edit", pk=pk)
            try:
                result = delete_account(actor, member, reason[:500])
            except DeletionRefused as exc:
                messages.error(request, f"Not deleted: {exc}.")
                return redirect("member_edit", pk=pk)
            messages.success(
                request,
                f"Account deleted. {result['withdrawn']} future sign-up(s) withdrawn; {result['agreements']} signed agreement(s) kept.",
            )
            return redirect("members")
        elif action == "temporary_password" and may_issue_temporary_password(actor, member):
            temp_password = issue_temporary_password(actor, member)
            hours = int(setting("defaults.temporary_password_expiry_hours", 72))
            messages.success(
                request,
                f"Temporary password issued. It works once, within {hours} hours, and is shown only here.",
            )
        elif (
            action == "shut"
            and actor.may("archive_members")
            and member != actor
            and may_set_access(actor, member)
        ):
            close_account(actor, member, request.POST.get("reason", ""))
            messages.success(
                request,
                f"{member.short_name}'s account is closed. Their record is kept; archive it "
                "when you are ready to file them away.",
            )
            return redirect("member_edit", pk=member.pk)
        elif action == "close" and may_set_access(actor, member):
            if member == actor:
                messages.error(request, "You cannot suspend your own account.")
            else:
                suspend(actor, member, request.POST.get("reason", ""))
                messages.success(request, f"{member.short_name} is suspended.")
                return redirect("member_edit", pk=member.pk)
        elif action == "reopen" and _may_readmit(actor, member):
            # Back as a member, whether they asked to leave or somebody suspended them; a level
            # above that is granted deliberately, by somebody who holds it (§2.3).
            readmit(actor, member)
            messages.success(request, f"{member.short_name} is a member again.")
            return redirect("member_edit", pk=member.pk)
        elif (
            action == "archive" and actor.may("archive_members") and may_set_access(actor, member)
        ):  # FR-125
            if member == actor:
                messages.error(request, "You cannot archive your own account.")
                return redirect("member_edit", pk=member.pk)
            try:
                archive_member(actor, member, request.POST.get("reason", ""))
            except ArchiveRefused as exc:
                messages.error(request, f"Not archived: {exc}.")
            else:
                messages.success(
                    request,
                    f"{member.short_name} is in the archive. Nothing of theirs was deleted, and "
                    "an advisor can bring them back.",
                )
            return redirect("member_edit", pk=member.pk)
        elif action == "restore" and actor.may("archive_members") and may_set_access(actor, member):
            restore_member(actor, member)
            messages.success(
                request,
                f"{member.short_name} is out of the archive, still {member.status_label.lower()}. "
                "Give them access back when they are a member again.",
            )
            return redirect("member_edit", pk=member.pk)
        elif (
            action == "admit" and member.is_provisional and may_review
        ):  # FR-121: any officer reviews
            entry.admit(actor, member)
            messages.success(request, f"{member.short_name} is now a member.")
            return redirect("member_edit", pk=member.pk)
        elif action == "decline" and member.is_provisional and may_review:
            entry.decline(actor, member, request.POST.get("reason", "").strip()[:300])
            messages.success(request, f"{member.short_name} declined.")
            return redirect("member_edit", pk=member.pk)
        elif action == "mark_verified" and may_waive:  # FR-120: the officer's waiver
            try:
                done = entry.mark_verified(actor, member)
            except (addresses.AddressInUse, addresses.GuardianApproves) as exc:
                messages.error(request, str(exc))
            else:
                if done:
                    messages.success(request, "Address marked verified.")
                else:
                    messages.error(
                        request,
                        "Not marked: the address they joined with is no longer on the account. "
                        "Confirm one of their addresses on its own instead.",
                    )
            return redirect("member_edit", pk=member.pk)
        else:
            raise Http404

    ctx_ladder = ladder()
    page = render(
        request,
        "accounts/member_edit.html",
        {
            "member": member,
            "form": form,
            "ladder": ctx_ladder,
            "readonly_rows": readonly_rows(actor, member),
            # What the card over these fields is called. On your own account they are your
            # details; on somebody else's they are what this reader may manage.
            "manage_heading": "Details" if member == actor else "Manage",
            "addresses": addresses.state(member),
            "address_subject_is_self": member == actor,
            # Which address controls this reader has on this account; the page draws
            # nothing the POST would refuse.
            "address_may_edit": views_addresses.may_edit(actor, member),
            "address_may_correct": views_addresses.may_correct(actor, member),
            "address_for_guardians": member != actor and addresses.guardians_approve(member),
            "deletion": deletion_effects(member) if actor.may("delete_accounts") else None,
            "can_revoke": actor.may("approve_agreements"),
            "temp_password": temp_password,
            "standing": _standing(member),
            "guardian_links": list(guardians_of(member, active_only=False)),
            "wards": list(member.wards.filter(active=True).select_related("minor")),
            "can_convert": actor.may("convert_minor_accounts"),
            "is_self": member == actor,
            "security": _security(member) if member == actor else None,
            "can_set_access": may_set_access(actor, member),
            "may_review": may_review,
            "may_waive": may_waive,
            "can_issue_temp": may_issue_temporary_password(actor, member),
            "can_readmit": _may_readmit(actor, member),
            # Archiving is the second step, offered only for an account already Closed or
            # Suspended.
            "can_archive": (
                actor.may("archive_members")
                and member != actor
                and may_set_access(actor, member)
                and not member.is_archived
                and member.status in ("closed", "suspended")
            ),
            "can_restore": (
                actor.may("archive_members")
                and may_set_access(actor, member)
                and member.is_archived
            ),
            "can_close": (
                actor.may("archive_members")
                and member != actor
                and may_set_access(actor, member)
                and member.has_access
            ),
            "no_access_because": _no_access_because(member),
            **(_preferences(member) if member == actor else {}),
        },
    )
    if temp_password:  # a password on the page: never kept for the back button after signing out
        add_never_cache_headers(page)
    return page


@login_required
def hours(request):
    """FR-124: credited hours per member for one entry-link label (a course), with CSV."""
    if not request.user.may("view_reports"):
        raise Http404
    from django.http import HttpResponse

    from apps.events.services.hours import course_report

    from .models import EntryLink

    labels = list(EntryLink.objects.order_by("label").values_list("label", flat=True).distinct())
    label = request.GET.get("course", "") or (labels[0] if labels else "")
    report = course_report(label) if label else {"label": "", "rows": [], "totals": []}
    if request.GET.get("format") == "csv" and label:
        if not request.user.may("view_member_records"):
            raise Http404  # the export carries each member's address
        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = f'attachment; filename="hours-{label}.csv"'.replace(" ", "_")
        w = csv_writer(resp)
        w.writerow(
            [
                "Last name",
                "First name",
                "Callsign",
                "Email",
                "Event",
                "Slot start (UTC)",
                "Slot end (UTC)",
                "Checked in (UTC)",
                "No-show",
                "Credited hours",
            ]
        )
        for r in report["rows"]:
            su = r["signup"]
            w.writerow(
                [
                    su.user.last_name,
                    su.user.first_name,
                    su.user.callsign,
                    su.user.email,
                    su.slot.event.title,
                    su.slot.start.strftime("%Y-%m-%d %H:%M"),
                    su.slot.end.strftime("%Y-%m-%d %H:%M"),
                    su.checked_in_at.strftime("%Y-%m-%d %H:%M") if su.checked_in_at else "",
                    "yes" if su.no_show else "",
                    r["hours"],
                ]
            )
        w.writerow([])
        for u, total in report["totals"]:
            w.writerow(
                [
                    u.last_name,
                    u.first_name,
                    u.callsign,
                    u.email,
                    "TOTAL",
                    "",
                    "",
                    "",
                    "",
                    round(total, 2),
                ]
            )
        # §4.2: personal data leaves only by an audited action; this carries addresses.
        record(
            request.user,
            "report.hours_exported",
            after={"course": label, "rows": len(report["rows"]), "contacts": True},
        )
        return resp
    return render(
        request, "accounts/hours.html", {"labels": labels, "label": label, "report": report}
    )
