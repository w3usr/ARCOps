"""Agreements: sign in one workflow (FR-22), approve (FR-25), view the computer password (FR-33)."""

import datetime as dt

from cryptography.fernet import InvalidToken
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from apps.accounts import views_addresses
from apps.accounts.adapter import client_ip
from apps.accounts.reauth import COMPUTER_PASSWORD, ask, is_confirmed, spend
from apps.ops import when
from apps.ops.audit import record
from apps.ops.config import institution_domains, setting
from apps.ops.tables import chosen, csv_writer, export_url, sorted_columns, summary

from .models import AgreementTemplate, CredentialDecision, CredentialType, SignedAgreement
from .services import approve, default_expiry, holds, log_decision, reveal_shared_secret

# How long a decline can still be turned round from the log. Past it, the member signs again;
# a decision nobody corrected within a month was a decision rather than a slip.
DECLINED_WINDOW_DAYS = 30

# The record of what has been decided, under the queue. Every column sorts and every column
# narrows, in the words the members directory uses: a log of the approval actions taken that
# can be searched, filtered and sorted (FR-25).
DECISION_COLUMNS = [
    {"key": "at", "label": "When"},
    {"key": "member", "label": "Member"},
    {"key": "callsign", "label": "Callsign"},
    {"key": "agreement", "label": "Agreement"},
    {"key": "action", "label": "Action"},
    {"key": "by", "label": "By"},
]


def _applicable_templates(user):
    return [
        t
        for t in AgreementTemplate.objects.filter(is_current=True)
        if user.category in (t.audience or [])
    ]


@login_required
def agreements(request):
    if not request.user.is_member:
        raise Http404  # FR-121: Provisional members neither see nor sign agreements
    if request.user.under_18:
        return render(request, "credentials/minor.html")  # minors do not sign (FR-22)
    templates = _applicable_templates(request.user)
    mine = {
        a.template_id: a
        for a in SignedAgreement.objects.filter(user=request.user).order_by("signed_at")
    }
    notice_days = int(setting("defaults.agreement_expiry_notice_days", 30))
    today = timezone.now().date()
    # the member's latest signature per agreement key, whichever version it was on
    latest = {}
    for a in (
        SignedAgreement.objects.filter(user=request.user)
        .select_related("template")
        .order_by("signed_at")
    ):
        if a.template:
            latest[a.template.key] = a
    proved = institution_address_proved(request.user)
    rows = []
    for t in templates:
        a = mine.get(t.pk) or latest.get(t.key)
        if a is not None:
            a.expiring_soon = bool(
                a.state == SignedAgreement.State.APPROVED
                and a.expires_on
                and (a.expires_on - today).days <= notice_days
            )
        # Signing is refused without a proved institution address (FR-27), so the page says so
        # in place of the form rather than letting somebody fill it in and be turned away.
        rows.append((t, a, credential_needs_institution(t.credential) and not proved))
    return render(
        request,
        "credentials/agreements.html",
        {
            "rows": rows,
            "institution_domain": institution_domain_label(),
            "my_account_url": reverse("member_edit", args=[request.user.pk]) + "#addresses",
        },
    )


@login_required
@require_POST
def sign(request, template_id):
    if not request.user.is_member:
        raise Http404
    if request.user.under_18:
        raise Http404
    t = get_object_or_404(AgreementTemplate, pk=template_id, is_current=True)
    if request.user.category not in (t.audience or []):
        raise Http404
    # The address comes first, not last (FR-27): the applicant confirms their institution
    # account before they can sign any agreement.
    #
    # It used to be asked only at approval, which let somebody sign, wait, and then be told the
    # thing they could have fixed first. Asking here means a signature in the queue is one an
    # approver can actually act on.
    if credential_needs_institution(t.credential) and not institution_address_proved(request.user):
        messages.error(
            request,
            f"Prove your {institution_domain_label()} address first: on your profile, add it if "
            "it is not there, have a link sent to it from beside it, and open that link; or ask "
            "an officer to confirm it for you.",
        )
        return redirect("agreements")
    if (
        request.POST.get("affirm") != "on"
        or request.POST.get("signer_name", "").strip().lower() != request.user.full_name.lower()
    ):
        messages.error(request, "Type your full name exactly and tick the affirmation to sign.")
        return redirect("agreements")
    # Signing twice is one act recorded twice, not two signatures. The form is gone from the
    # page once something is awaiting approval, so a second submission is a double-click or a
    # resubmitted POST; either way the member has signed, and saying so is the honest answer.
    # Nothing is created, so no second PDF is rendered and the approvers are not told again.
    already = SignedAgreement.objects.filter(
        user=request.user, template=t, state=SignedAgreement.State.SIGNED
    ).first()
    if already:
        messages.info(request, f"You have already signed {t.title}. It is awaiting approval.")
        return redirect("agreements")
    try:
        with transaction.atomic():  # the failed insert rolls back alone
            a = SignedAgreement.objects.create(
                user=request.user,
                template=t,
                credential=t.credential,
                signer_name=request.POST["signer_name"].strip(),
                signer_ip=client_ip(request) or None,  # REMOTE_ADDR is empty behind nginx
                content_hash=t.content_hash,
            )
    except IntegrityError:
        # The two arrived together and the other one won. The database is what decides this,
        # because the check above cannot: between reading and writing there is room for both.
        messages.info(request, f"You have already signed {t.title}. It is awaiting approval.")
        return redirect("agreements")
    record(request.user, "agreement.signed", a, after={"template": t.key, "version": t.version})
    try:
        from .services import store_agreement_pdf

        store_agreement_pdf(a)  # FR-23: the text as signed, kept immutably
    except Exception:  # noqa: BLE001 - the signature stands even if the renderer is unavailable
        import logging

        logging.getLogger(__name__).exception("agreement PDF not rendered for %s", a.pk)
    from django.conf import settings as dj

    from apps.comms.services import send

    from .services import approvers

    link = dj.SITE_URL + reverse("approvals")
    for ap in approvers():
        send(
            "agreement.submitted",
            ap,
            "agreement",
            {"person": request.user, "title": t.title, "link": link},
            link=link,
        )
    messages.success(request, f"Signed: {t.title}. It now awaits approval.")
    return redirect("agreements")


# Which credentials may not be approved without an institution address on the account. Station
# and computer access both open a real door, and an address at the institution's own domain is
# the evidence that somebody has been through the institution's own checks.
#
# The workflow requires one first, for the computer agreement as well as the station one, so
# that everybody granted real access has been through the institution's own checks or is at
# least in its directory.
#
# It was asked of a community member's station access alone (FR-27), which let everybody else
# through: a student or a faculty member with only a personal address was approved without one.


def credential_needs_institution(credential) -> bool:
    """Whether this credential may not be granted without a proved institution address."""
    wanted = setting("credentials_needing_institution_email", ["station_access", "it_access"]) or []
    return credential.key in set(wanted) and bool(institution_domains())


def institution_domain_label() -> str:
    """The institution's domains as a person reads them: one, or several joined by "or"."""
    return " or ".join(institution_domains())


def institution_address_proved(user) -> bool:
    """Whether the member holds an institution address somebody actually proved (§2.6)."""
    return institution_address_ok(_institution_address(user, proven_only=True))


def institution_address_ok(address: str) -> bool:
    address = (address or "").strip().lower()
    return any(address.endswith("@" + d) for d in institution_domains())


@login_required
def approvals(request):
    # A capability of the level, not of a club position: faculty advisors approve access
    # agreements; club officers do not.
    if not request.user.may("approve_agreements"):
        raise Http404
    # Only signatures somebody could act on. An account is ended four ways -- closed, suspended,
    # archived, deleted -- and the first two leave `is_active` alone and empty the groups
    # instead, so the test is the one the accounts manager already documents: in a group, or a
    # superuser, and able to sign in. Approving any of the four would grant access to nobody.
    rows = _queue_rows(_queue())
    if request.GET.get("format") == "csv" and request.GET.get("report") == "decisions":
        return _decisions_csv(request)
    return render(
        request,
        "credentials/approvals.html",
        {
            "queue": rows,
            "institution_domain": institution_domain_label(),
            **_decision_log(request),
        },
    )


def _queue():
    """Signatures waiting for a decision from accounts that can hold access."""
    from apps.accounts.models import User

    return SignedAgreement.objects.filter(
        state=SignedAgreement.State.SIGNED, user__in=User.objects.with_access()
    ).select_related("user", "template", "credential")


def _queue_rows(queue) -> list[dict]:
    # the institution address is a row on the account now, so the page is handed it per agreement
    return [
        {
            "a": a,
            "institution_address": _institution_address(a.user),
            "institution_rows": list(a.user.addresses.filter(kind="institution")),
            "needs_institution": credential_needs_institution(a.credential)
            and not institution_address_ok(_institution_address(a.user, proven_only=True)),
            "expires": _expiry_default(a),
        }
        for a in queue
    ]


@login_required
@require_POST
def approve_many(request):
    """FR-28: the re-sign queue worked through in bulk. The ticked signatures are listed with
    their default expiry for one confirmation that names the count; each is then approved on
    its own, recorded and told as a single approval is (FR-128). A signature FR-27 blocks is
    left out, and the message says which."""
    if not request.user.may("approve_agreements"):
        raise Http404
    rows = _queue_rows(_queue().filter(pk__in=request.POST.getlist("pick")).order_by("signed_at"))
    if not rows:
        messages.error(request, "Tick at least one signature first.")
        return redirect("approvals")
    ready = [r for r in rows if not r["needs_institution"]]
    blocked = [r for r in rows if r["needs_institution"]]
    if request.POST.get("confirm") != "yes":
        return render(
            request,
            "credentials/approve_many.html",
            {"ready": ready, "blocked": blocked, "institution_domain": institution_domain_label()},
        )
    for r in ready:
        approve(request.user, r["a"])
    if ready:
        messages.success(
            request, f"Approved {len(ready)} signature{'s' if len(ready) != 1 else ''}."
        )
    if blocked:
        names = ", ".join(r["a"].user.full_name for r in blocked)
        messages.error(
            request, f"Not approved, still waiting for a confirmed institution address: {names}."
        )
    return redirect("approvals")


def _decisions_csv(request):
    """The log as a file: the search, both filters and the sort, the same as the screen."""

    from django.http import HttpResponse

    context = _decision_log(request)
    rows = context["log"].paginator.object_list
    resp = HttpResponse(content_type="text/csv")
    resp["Content-Disposition"] = 'attachment; filename="access-decisions.csv"'
    w = csv_writer(resp)
    w.writerow(
        [
            "when_utc",
            "last_name",
            "first_name",
            "callsign",
            "agreement",
            "action",
            "by",
            "expires_on",
            "note",
        ]
    )
    for d in rows:
        a = d.agreement
        w.writerow(
            [
                d.at.strftime("%Y-%m-%d %H:%M"),
                a.user.last_name,
                a.user.first_name,
                a.user.callsign,
                a.template.title if a.template else a.credential.label,
                d.get_action_display(),
                d.actor_label,
                d.expires_on.isoformat() if d.expires_on else "",
                d.note,
            ]
        )
    record(
        request.user,
        "report.decisions_exported",
        after={"rows": len(rows), "narrowed": context["log_narrowed"]},
    )
    return resp


def _decision_log(request) -> dict:
    """The log under the queue: what has been decided, searchable, filterable, sortable.

    It is the approver's own record of their own work, which is why it lives on their page and
    not in the admin behind `view_audit_log` (§2.1). The rows come from `CredentialDecision`,
    which keeps every decision rather than only the latest, so a decline and the approval that
    corrected it are both here, in order.
    """
    q = request.GET.get("q", "").strip()
    picked = chosen(request, "action", "credential")

    qs = CredentialDecision.objects.select_related(
        "agreement__user", "agreement__credential", "agreement__template", "actor"
    )
    if q:
        qs = qs.filter(
            Q(agreement__user__first_name__icontains=q)
            | Q(agreement__user__last_name__icontains=q)
            | Q(agreement__user__preferred_name__icontains=q)
            | Q(agreement__user__callsign__icontains=q)
            | Q(agreement__template__title__icontains=q)
            | Q(agreement__credential__label__icontains=q)
        ).distinct()
    if picked["action"]:
        qs = qs.filter(action__in=picked["action"])
    if picked["credential"]:
        qs = qs.filter(agreement__credential__key__in=picked["credential"])

    order = {
        "at": "at",
        "member": "agreement__user__last_name",
        "callsign": "agreement__user__callsign",
        "agreement": "agreement__credential__label",
        "action": "action",
        "by": "actor_label",
    }
    sort, descending, columns = sorted_columns(
        request, DECISION_COLUMNS, order, "at", default_desc=True
    )
    field = order[sort]
    # Every sort ends the same way, so reversing a column truly reverses the page.
    qs = qs.order_by(f"{'-' if descending else ''}{field}", "-at", "-pk")

    action_choices = list(CredentialDecision.Action.choices)
    credential_choices = [
        (c.key, c.label)
        for c in CredentialType.objects.filter(established_by="agreement").order_by("label")
    ]
    narrowed = bool(q or any(picked.values()))
    page = Paginator(qs, 50).get_page(request.GET.get("page"))
    # A decline is reversible from its own row, while it is still what stands and still recent.
    since = timezone.now() - dt.timedelta(days=DECLINED_WINDOW_DAYS)
    for d in page:
        reversible = (
            d.action == CredentialDecision.Action.DECLINED
            and d.agreement.state == SignedAgreement.State.DECLINED
            and d.at >= since
        )
        # For the page; none of the three is stored.
        d.reversible = reversible  # type: ignore[attr-defined]
        d.expires = _expiry_default(d.agreement) if reversible else None  # type: ignore[attr-defined]
        d.needs_institution = (  # type: ignore[attr-defined]
            reversible
            and credential_needs_institution(d.agreement.credential)
            and not (institution_address_ok(_institution_address(d.agreement.user)))
        )
    pager = request.GET.copy()
    pager.pop("page", None)
    return {
        "log": page,
        "log_q": q,
        "log_chosen": picked,
        "log_columns": columns,
        "log_sort": sort,
        "log_dir": "desc" if descending else "asc",
        "log_narrowed": narrowed,
        "log_pager": pager.urlencode(),
        "action_choices": action_choices,
        "log_credential_choices": credential_choices,
        "log_summaries": {
            "action": summary(action_choices, picked["action"], "action"),
            "credential": summary(credential_choices, picked["credential"], "credential"),
        },
        "log_csv_url": export_url(request, report="decisions"),
    }


def _expiry_default(a: SignedAgreement) -> dt.date:
    """FR-25: the expiry an approval today would get, which the Approve box starts from."""
    return default_expiry(timezone.now().date(), a.credential.default_expiry)


@login_required
@require_POST
def decide(request, pk):
    if not request.user.may("approve_agreements"):
        raise Http404
    # A declined signature can still be approved: the decline may have been a slip, and making
    # the member sign again to undo somebody else's mistake is the wrong way round (FR-22).
    a = get_object_or_404(
        SignedAgreement,
        pk=pk,
        state__in=[SignedAgreement.State.SIGNED, SignedAgreement.State.DECLINED],
    )
    # The same test the queue applies, for whoever still holds the URL. Closing, suspending,
    # archiving and deleting all end with an account that cannot hold access, and granting it
    # would be granting it to nobody.
    #
    # The signature is kept rather than withdrawn. Three of the four are reversible, and
    # `restore_member` promises that nothing was lost while the record was away, so it returns
    # to the queue with the member. Deletion is the one that is not, and the message does not
    # promise otherwise.
    if not (a.user.is_active and a.user.has_access):
        if a.user.deleted_at:
            messages.error(
                request,
                f"{a.user.display_first}'s account has been deleted. What they signed is kept "
                "as a record, but there is nobody left to grant access to.",
            )
        else:
            # Archiving closes the account on its way in, so the status alone would say "closed"
            # of a record that is in the archive. Name the archive: it is where the reader has
            # to go to bring the account back.
            where = "archived" if a.user.is_archived else a.user.status_label.lower()
            messages.error(
                request,
                f"{a.user.display_first}'s account is {where}, so there is nobody to grant "
                "access to. Give the account access again first; what they signed is kept and "
                "comes back with them.",
            )
        return redirect("approvals")
    if request.POST.get("action") in ("address_confirm", "address_add"):
        # FR-126 from the row FR-27 blocks: an approver who knows the address is theirs confirms
        # it there, rather than finding the member's Edit page to do it. The same handler as that
        # page, so who may add or confirm an address stays decided in one place.
        handled = views_addresses.handle(request, a.user)
        # Adding to one's own account first goes by Confirm Access, which `handled` leads to.
        return handled if handled not in (True, False) else redirect("approvals")
    was_declined = a.state == SignedAgreement.State.DECLINED
    if was_declined and request.POST.get("decision") != "approve":
        messages.error(request, "That agreement is already declined.")
        return redirect("approvals")
    if was_declined and a.approved_at < timezone.now() - dt.timedelta(days=DECLINED_WINDOW_DAYS):
        # FR-25: a decline is reversed while it is recent; after that it stands.
        messages.error(
            request,
            f"That decline is more than {DECLINED_WINDOW_DAYS} days old, so it stands. "
            "The member signs again to be considered afresh.",
        )
        return redirect("approvals")
    if request.POST.get("decision") == "approve":
        # FR-25: approving sets the expiry; the box holds the default until the approver changes it.
        expires_on = None
        if typed := request.POST.get("expires_on", "").strip():
            try:
                expires_on = dt.date.fromisoformat(typed)
            except ValueError:
                expires_on = dt.date.min
            if expires_on <= timezone.now().date():
                messages.error(request, "Not approved: the expiry has to be a date after today.")
                return redirect("approvals")
        if credential_needs_institution(a.credential):
            # FR-27, tightened. The evidence is a **confirmed** institution address, and
            # approving is not where an address gets confirmed: the standard is confirmation,
            # with a manual confirmation as the override. That
            # override is "Confirm it myself", an officer's waiver that needs no mail (FR-126), on
            # the member's own page and on this row of the queue. Typing an address here used to
            # stand in for it, which meant one person's address could be evidence about
            # another, and meant nobody had ever stood behind the address at all.
            held = _institution_address(a.user, proven_only=True)
            if not institution_address_ok(held):
                domains = ", ".join(institution_domains())
                if request.user.may("manage_member_addresses"):
                    then = (
                        "Confirm it yourself on its row if you know it is theirs, or ask them to."
                    )
                else:
                    then = format_html(
                        'Please have the applicant confirm one on <a href="{}">their profile</a>.',
                        reverse("member_edit", args=[a.user.pk]) + "#addresses",
                    )
                messages.error(
                    request,
                    format_html(
                        "This agreement cannot be approved until the applicant has a confirmed "
                        "{} email address linked to their account. {}",
                        domains,
                        then,
                    ),
                )
                return redirect("approvals")
        if was_declined:
            # Reversing a decline says why, so the record tells a mis-click from a change of
            # mind. Both are legitimate; only one of them is an error, and a log that cannot
            # tell them apart is the thing that made the reversal feel unsafe.
            why = (request.POST.get("reversal_reason") or "").strip()
            if not why:
                messages.error(
                    request,
                    "Say why the decision is being reversed: a slip and a change of mind "
                    "read the same in the record otherwise.",
                )
                return redirect("approvals")
        else:
            why = ""
        a.decision_reason = ""  # the reason it was declined for no longer describes it
        approve(request.user, a, expires_on=expires_on, note=why)
        messages.success(
            request,
            ("Decision reversed. Approved, expires " if was_declined else "Approved; expires ")
            + f"{when.day(a.expires_on)}.",
        )
    else:
        a.state = SignedAgreement.State.DECLINED
        a.decision_reason = request.POST.get("reason", "")
        a.approver = request.user
        a.approved_at = timezone.now()
        a.save()
        record(request.user, "agreement.declined", a, after={"reason": a.decision_reason})
        log_decision(a, CredentialDecision.Action.DECLINED, request.user, note=a.decision_reason)
        from django.conf import settings as dj

        from apps.comms.services import send

        send(
            "agreement.declined",
            a.user,
            "agreement",
            {
                "title": a.template.title,
                "reason": a.decision_reason,
                "link": dj.SITE_URL + reverse("agreements"),
            },
            link=dj.SITE_URL + reverse("agreements"),
        )
        messages.info(request, "Declined.")
    return redirect("approvals")


@never_cache  # shows a password: never kept for the back button after signing out
@login_required
def computer_password(request):
    """FR-33: the shared password, behind Confirm Access, asked for every single time.

    This page used to ask for the account's own password in a box of its own, which took a
    password and nothing else while the rest of the site had moved on to passkeys. It is the
    same Confirm Access the level step-up uses now, so there is one screen
    and one implementation; `apps.accounts.reauth` is what makes the proof good for this one
    view and no more, so a reload asks again.
    """
    today = timezone.now().date()
    if request.user.under_18 or not holds(request.user, "it_access", today):
        return render(request, "credentials/password_denied.html", status=403)
    if not is_confirmed(request, COMPUTER_PASSWORD, request.get_full_path()):
        return redirect(ask(request, COMPUTER_PASSWORD, request.get_full_path()))
    try:
        secret = reveal_shared_secret(request.user)
    except RuntimeError:
        messages.error(request, "The encryption key is not configured on this server.")
        secret = None
    except InvalidToken:  # saved under a key that has since been replaced
        messages.error(
            request,
            "The password was saved under an earlier encryption key and cannot be read. "
            "Ask whoever manages the password to set it again.",
        )
        secret = None
    if secret:
        spend(request, COMPUTER_PASSWORD)  # good for this view of it, not for the next
    return render(request, "credentials/password.html", {"secret": secret})


# What counts as evidence that the institution knows this person: they opened a link sent to
# that mailbox, or somebody with the standing to say so confirmed it by hand. An address an
# officer merely typed onto an invitation is not, because the person may have arrived by a link
# that was copied and passed on.
PROVEN = ("mailbox", "officer")


def _institution_address(user, *, proven_only: bool = False) -> str:
    """The institution address on the account, if there is one (FR-27)."""
    rows = user.addresses.filter(kind="institution")
    if proven_only:
        rows = rows.filter(confirmed=True, proof__in=PROVEN)
    row = rows.first()
    return row.address if row else ""
