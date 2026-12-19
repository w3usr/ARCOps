"""Credential rules: expiry (FR-25), who holds what (FR-26, FR-61), license refresh (TR-13)."""

from __future__ import annotations

import datetime as dt
import functools
import hashlib
import re

from cryptography.fernet import Fernet
from django.conf import settings
from django.urls import reverse
from django.utils import timezone

from apps.ops import when
from apps.ops.audit import record
from apps.ops.config import normalise_static_path, setting

from .models import (
    AgreementTemplate,
    CredentialDecision,
    CredentialType,
    LicenseRecord,
    SharedSecret,
    SignedAgreement,
    UlsLicense,
)


def default_expiry(approved_on: dt.date, rule: str) -> dt.date:
    """FR-25. `next_september_1_skip_august`: the next 1 September, except that an approval in
    August runs to the 1 September of the following year. `one_year`: a year from approval."""
    if rule == "next_september_1_skip_august":
        year = approved_on.year
        if approved_on.month >= 8:  # September onward -> next year's; August -> also next year's
            year += 1
        return dt.date(year, 9, 1)
    return (
        dt.date(approved_on.year + 1, approved_on.month, approved_on.day)
        if not (approved_on.month == 2 and approved_on.day == 29)
        else dt.date(approved_on.year + 1, 2, 28)
    )


def ladder() -> list[str]:
    return list(setting("license_ladder", ["Novice", "Technician", "General", "Advanced", "Extra"]))


def class_rank(cls: str | None) -> int:
    lad = ladder()
    return lad.index(cls) if cls in lad else -1


def has_valid_license(user, on: dt.date, min_class: str | None = None) -> bool:
    # The relation asks the database itself when it was not fetched with the member; fetched
    # and empty, it is the answer, and asking again cost a query on every check.
    lic = getattr(user, "license", None)
    if not lic or lic.effective_status != "active":
        return False
    if lic.effective_expiry and lic.effective_expiry < on:
        return False
    if min_class and class_rank(lic.effective_class) < class_rank(min_class):
        return False
    return True


def holds_agreement(user, credential_key: str, on: dt.date) -> bool:
    """Approved and unexpired is the tested fact (FR-26)."""
    return (
        SignedAgreement.objects.filter(
            user=user, credential__key=credential_key, state=SignedAgreement.State.APPROVED
        )
        .filter(models_q_unexpired(on))
        .exists()
    )


def held_agreements(user_ids) -> dict[tuple[int, str], list]:
    """(user id, credential key) -> the expiry dates of that person's approved agreements, read in
    one query for many people; `holds_in` answers holds_agreement from it."""
    held: dict[tuple[int, str], list] = {}
    for user_id, key, expires in SignedAgreement.objects.filter(
        user__in=set(user_ids), state=SignedAgreement.State.APPROVED
    ).values_list("user_id", "credential__key", "expires_on"):
        held.setdefault((user_id, key), []).append(expires)
    return held


def holds_in(held: dict, user_id: int, credential_key: str, on: dt.date) -> bool:
    return any(e is None or e >= on for e in held.get((user_id, credential_key), ()))


def models_q_unexpired(on: dt.date):
    from django.db.models import Q

    return Q(expires_on__isnull=True) | Q(expires_on__gte=on)


def holds(user, credential_key: str, on: dt.date, min_class: str | None = None) -> bool:
    if credential_key == "amateur_license":
        return has_valid_license(user, on, min_class)
    return holds_agreement(user, credential_key, on)


def log_decision(agreement, action: str, actor=None, note: str = "", expires_on=None):
    """Write one line of the record of what has been decided about somebody's access.

    Called from the five places a decision is made: approving, approving after a decline,
    declining, revoking, and the two ways an approval ends by itself. The actor is frozen into a
    label the way the audit log freezes it, so a decision outlives the account that made it and
    a job reads as "system" (FR-25).
    """
    from .models import CredentialDecision

    guardian = getattr(actor, "acting_guardian", None)
    label = f"{guardian} acting for {actor}" if guardian else (str(actor) if actor else "system")
    return CredentialDecision.objects.create(
        agreement=agreement,
        action=action,
        actor=(guardian or actor) if getattr(guardian or actor, "pk", None) else None,
        actor_label=label,
        note=note or "",
        expires_on=expires_on,
    )


def approve(
    actor, agreement: SignedAgreement, expires_on: dt.date | None = None, note: str = ""
) -> SignedAgreement:
    after_decline = agreement.state == SignedAgreement.State.DECLINED
    rule = agreement.credential.default_expiry
    agreement.expires_on = expires_on or default_expiry(timezone.now().date(), rule)
    agreement.state = SignedAgreement.State.APPROVED
    agreement.approver = actor
    agreement.approved_at = timezone.now()
    agreement.save()
    # A renewal replaces the approval it renews: left standing, its own expiry told somebody
    # who holds a valid approval that their access had lapsed. Only earlier signatures of the
    # same agreement (any version, as FR-30 matches) are renewed: a newer approval, or another
    # agreement granting the same access, stands.
    same = (
        {"template__key": agreement.template.key}
        if agreement.template
        else {"credential": agreement.credential}
    )
    today = timezone.now().date()
    for old in SignedAgreement.objects.filter(
        user=agreement.user,
        state=SignedAgreement.State.APPROVED,
        signed_at__lt=agreement.signed_at,
        **same,
    ).exclude(pk=agreement.pk):
        old.state = SignedAgreement.State.EXPIRED
        old.expires_on = min(old.expires_on or today, today)
        old.decision_reason = "replaced by a later approval"
        old.notice_expiry_sent_on = today  # nothing lapsed, so nothing to tell
        old.save(update_fields=["state", "expires_on", "decision_reason", "notice_expiry_sent_on"])
        record(actor, "agreement.superseded", old, after={"by": agreement.pk})
        log_decision(old, CredentialDecision.Action.SUPERSEDED, actor, note=old.decision_reason)
    record(
        actor,
        "agreement.approved",
        agreement,
        after={"expires_on": agreement.expires_on.isoformat()},
    )
    log_decision(
        agreement,
        CredentialDecision.Action.APPROVED_AFTER_DECLINE
        if after_decline
        else CredentialDecision.Action.APPROVED,
        actor,
        note=note,
        expires_on=agreement.expires_on,
    )
    from apps.comms.services import send

    send(
        "agreement.approved",
        agreement.user,
        "agreement",
        {
            "title": agreement.template.title if agreement.template else agreement.credential.label,
            "approver": actor.full_name if actor else "an approver",
            "expires": agreement.expires_on,
        },
        link=settings.SITE_URL + reverse("agreements"),
    )
    try:
        store_agreement_pdf(agreement)  # FR-23: the approval block joins the record
    except Exception:  # noqa: BLE001
        import logging

        logging.getLogger(__name__).exception("agreement PDF not re-rendered for %s", agreement.pk)
    return agreement


def approvers():
    """Everyone who may approve access to the station: faculty advisors and sysadmins (§2.1)."""
    from apps.ops.groups import people_who_may

    return list(people_who_may("approve_agreements"))


def expire_due(now=None) -> int:
    """`agreements:expiry` (TR-11): move past-due approvals to expired (FR-28). `now` is the
    job's, so a rehearsal with --now moves expiry as well as the notices."""
    today = (now or timezone.now()).date()
    due = list(
        SignedAgreement.objects.filter(
            state=SignedAgreement.State.APPROVED, expires_on__lt=today
        ).select_related("credential", "user")
    )
    n = SignedAgreement.objects.filter(pk__in=[a.pk for a in due]).update(
        state=SignedAgreement.State.EXPIRED
    )
    if n:
        record(None, "agreements.expired", after={"count": n})
        # The audit log counts them; the approver's own record names each one (FR-25).
        for agreement in due:
            log_decision(
                agreement,
                CredentialDecision.Action.EXPIRED,
                None,
                note=f"reached its expiry date, {when.day(agreement.expires_on)}",
            )
    return n


def refresh_license_from_local_table(user) -> LicenseRecord:
    """FR-4/FR-14/FR-102: look the member's callsign up in the local ULS table (TR-13)."""
    lic, _ = LicenseRecord.objects.get_or_create(user=user, defaults={"callsign": user.callsign})
    lic.callsign = user.callsign
    # FR-16: while the member has not said whether the FCC's name is theirs, the callsign is not
    # counted as their license, so nothing of the FCC record is taken: someone who typed another
    # licensee's callsign held their class until they answered.
    row = (
        UlsLicense.objects.filter(callsign=user.callsign.upper()).first()
        if user.callsign and not user.pending_uls_name
        else None
    )
    if row:
        lic.licensee_name = row.licensee_name
        lic.operator_class = row.operator_class
        lic.licensee_type = row.applicant_type
        lic.status = row.status or "active"
        lic.grant_date = row.grant_date
        lic.expiry_date = row.expiry_date
        lic.frn = row.frn
        lic.source = "fcc_uls_local"
        # Notices are kept against the effective expiry, so an override date is not a renewal.
        if lic.expiry_notice_for and lic.expiry_notice_for != lic.effective_expiry:
            lic.expiry_notice_stage, lic.expiry_notice_for = 0, None  # renewed: notices start over
        if user.name_from_uls and not user.pending_uls_name and (row.first_name or row.last_name):
            # FR-8, FR-14: with a callsign the name is the ULS name, refreshed by the sync
            changed = []
            if row.first_name and user.first_name != row.first_name:
                user.first_name = row.first_name
                changed.append("first_name")
            if row.last_name and user.last_name != row.last_name:
                user.last_name = row.last_name
                changed.append("last_name")
            if user.middle_name != row.middle_initial:
                user.middle_name = row.middle_initial  # FR-4: the middle initial the FCC holds
                changed.append("middle_name")
            if changed:
                user.save(update_fields=changed)
    else:
        # Nothing on this record describes the callsign the member now holds, so none of it may
        # stay: a member who moved from a Technician callsign to one the FCC has no record of
        # kept the class, the licensee name and the expiry of the callsign they left. An
        # override was dropped by the callsign change
        # itself (apply_callsign, FR-102); the nightly sync leaves one alone (FR-15).
        lic.licensee_name = ""
        lic.operator_class = ""
        lic.licensee_type = ""
        lic.grant_date = None
        lic.expiry_date = None
        lic.frn = ""
        if lic.expiry_notice_for != lic.effective_expiry:  # an override's own date is kept
            lic.expiry_notice_stage, lic.expiry_notice_for = 0, None
        lic.status = "unverified"  # until the next import finds it
        lic.source = "fcc_uls_local"
    lic.retrieved_at = timezone.now()
    lic.save()
    return lic


def names_match(first_a: str, last_a: str, first_b: str, last_b: str) -> bool:
    """FR-16: the same person beyond a middle name or initial. First names match on their
    first token so 'Nathaniel A' and 'Nathaniel' agree; last names match whole."""
    fa = (first_a or "").strip().lower().split()
    fb = (first_b or "").strip().lower().split()
    return (
        bool(fa and fb)
        and fa[0] == fb[0]
        and (last_a or "").strip().lower() == (last_b or "").strip().lower()
    )


def apply_override(actor, lic: LicenseRecord, data: dict) -> LicenseRecord:
    """FR-15, FR-20: a sysadmin's override of class, status, expiry, name, or country, with a
    reason; shown as such wherever the value appears and never replaced by the sync."""
    before = {
        k: str(getattr(lic, k) or "")
        for k in (
            "override_class",
            "override_status",
            "override_expiry",
            "override_name",
            "override_country",
        )
    }
    for k in before:
        setattr(lic, k, data.get(k) or ("" if k != "override_expiry" else None))
    lic.override_reason = data.get("override_reason", "")
    lic.override_by = actor if lic.has_override else None
    lic.save()
    record(
        actor,
        "license.override",
        lic,
        before=before,
        after={k: str(getattr(lic, k) or "") for k in before} | {"reason": lic.override_reason},
    )
    return lic


def lift_override(actor, lic: LicenseRecord) -> LicenseRecord:
    return apply_override(actor, lic, {})


def expiry_notices(now=None) -> dict:
    """FR-17: one notice at 90 days, one at 30, one on expiry, per license per expiry date.
    Overrides count: the effective expiry is what the member is told."""
    from apps.comms.services import send

    now = now or timezone.now()
    today = now.date()
    sent = {"90": 0, "30": 0, "expired": 0}
    for lic in LicenseRecord.objects.select_related("user").exclude(
        status="unverified", override_status=""
    ):
        expiry = lic.effective_expiry
        if not expiry or not lic.user.is_active or not lic.user.has_access:
            continue
        reset = lic.expiry_notice_for != expiry
        if reset:
            lic.expiry_notice_stage, lic.expiry_notice_for = 0, expiry
        days = (expiry - today).days
        stage = 1 if days < 0 else 30 if days <= 30 else 90 if days <= 90 else 0
        already = (
            stage == lic.expiry_notice_stage
            or (stage == 90 and lic.expiry_notice_stage in (30, 1))
            or (stage == 30 and lic.expiry_notice_stage == 1)
        )
        if stage == 0 or already:
            if reset:
                lic.save(update_fields=["expiry_notice_stage", "expiry_notice_for"])
            continue
        key = "license.expired" if stage == 1 else "license.expiring"
        send(
            key,
            lic.user,
            "license_expiry",
            {
                "callsign": lic.callsign,
                "expiry": expiry,
                "days": max(days, 0),
                "license_class": lic.effective_class,
            },
            link=settings.SITE_URL + reverse("profile"),  # where the license card is (FR-112)
        )
        lic.expiry_notice_stage = stage
        lic.save(update_fields=["expiry_notice_stage", "expiry_notice_for"])
        sent["expired" if stage == 1 else str(stage)] += 1
    return sent


# ------------------------------------------------------------ shared secret ---
def _fernet() -> Fernet:
    key = settings.FIELD_ENCRYPTION_KEY
    if not key:
        raise RuntimeError("FIELD_ENCRYPTION_KEY is not set (TR-20)")
    return Fernet(key.encode() if isinstance(key, str) else key)


def set_shared_secret(
    actor, plaintext: str, effective_date: dt.date, name: str = "computer_account"
) -> None:
    obj, _ = SharedSecret.objects.get_or_create(
        name=name, defaults={"ciphertext": b"", "effective_date": effective_date}
    )
    obj.ciphertext = _fernet().encrypt(plaintext.encode("utf-8"))
    obj.effective_date = effective_date
    obj.set_by = actor
    obj.save()
    record(actor, "shared_secret.set", obj, after={"effective_date": effective_date.isoformat()})


def reveal_shared_secret(actor, name: str = "computer_account") -> str | None:
    """FR-33: every reveal is audited."""
    obj = SharedSecret.objects.filter(name=name).first()
    if not obj:
        return None
    record(actor, "shared_secret.viewed", obj)
    return _fernet().decrypt(bytes(obj.ciphertext)).decode("utf-8")


# ------------------------------------------------- agreements: expiry, revocation (FR-28, FR-29) ---


def agreement_expiry_run(now=None) -> dict:
    """FR-28: expire what is due; one notice per member covering every agreement expiring on
    the same date at 30 days and on the day; one summary to the approvers at each; FR-30: an
    approval of a superseded version past its re-sign date expires."""
    from django.conf import settings as dj
    from django.urls import reverse

    from apps.comms.services import send

    now = now or timezone.now()
    today = now.date()
    site = dj.SITE_URL
    notice_days = int(setting("defaults.agreement_expiry_notice_days", 30))

    # FR-30: superseded versions with a re-sign date that has passed
    superseded = 0
    for a in SignedAgreement.objects.filter(
        state=SignedAgreement.State.APPROVED, template__is_current=False
    ).select_related("template"):
        # The filter above reaches through the template, so every one here has it.
        key = a.template.key  # type: ignore[union-attr]
        newer = AgreementTemplate.objects.filter(key=key, is_current=True).first()
        if not (newer and newer.resign_by):
            continue
        # Valid through the re-sign date, as every other expiry is through its own date. That
        # date is the approval's end from the day it is known, so the notices and the expiry
        # below reach it like any other.
        a.expires_on = min(a.expires_on, newer.resign_by) if a.expires_on else newer.resign_by
        if newer.resign_by >= today:
            a.save(update_fields=["expires_on"])
        else:
            a.state = SignedAgreement.State.EXPIRED
            a.decision_reason = (
                f"superseded by version {newer.version}; re-sign was due {newer.resign_by}"
            )
            a.save(update_fields=["state", "expires_on", "decision_reason"])
            # This path wrote nothing anywhere until now: not the audit log, not the record the
            # approver reads. An approval that ended is a decision like any other.
            log_decision(a, CredentialDecision.Action.SUPERSEDED, None, note=a.decision_reason)
            superseded += 1
    expired_now = expire_due(now)

    def bundle(qs):
        by_user: dict = {}
        for a in qs.select_related("user", "template"):
            by_user.setdefault(a.user, []).append(a)
        return by_user

    sent30 = sent0 = 0
    link = site + reverse("agreements")
    # 30-day notices: approved, expiring within the window, not yet noticed
    soon = SignedAgreement.objects.filter(
        state=SignedAgreement.State.APPROVED,
        expires_on__gte=today,
        expires_on__lte=today + dt.timedelta(days=notice_days),
        notice_30_sent_on__isnull=True,
    )
    due_summary = []
    for user, items in bundle(soon).items():
        if not user.is_active or not user.has_access:
            continue
        expires = min(a.expires_on for a in items)
        send(
            "agreement.expiring",
            user,
            "agreement",
            {
                "expires": expires,
                "titles": [a.template.title if a.template else a.credential.label for a in items],
                "link": link,
            },
            link=link,
        )
        SignedAgreement.objects.filter(pk__in=[a.pk for a in items]).update(notice_30_sent_on=today)
        due_summary.append(
            f"{user.full_name}{' ' + user.callsign if user.callsign else ''}: {when.day(expires)}"
        )
        sent30 += 1
    # day-of notices: expired and not yet told. A week back, so a night the job failed (the mail
    # server down) delays the notice rather than losing it; the sent date keeps it to once.
    just = SignedAgreement.objects.filter(
        state=SignedAgreement.State.EXPIRED,
        expires_on__gte=today - dt.timedelta(days=7),
        expires_on__lte=today,
        notice_expiry_sent_on__isnull=True,
    ).select_related("credential")
    held = held_agreements(just.values_list("user_id", flat=True))
    expired_summary = []
    for user, items in bundle(just).items():
        # Renewed since: nothing has lapsed for them.
        items = [a for a in items if not holds_in(held, user.pk, a.credential.key, today)]
        if not items or not user.is_active or not user.has_access:
            continue
        send(
            "agreement.expired_notice",
            user,
            "agreement",
            {
                "expires": max(a.expires_on for a in items),
                "titles": [a.template.title if a.template else a.credential.label for a in items],
                "link": link,
            },
            link=link,
        )
        SignedAgreement.objects.filter(pk__in=[a.pk for a in items]).update(
            notice_expiry_sent_on=today
        )
        expired_summary.append(
            f"{user.full_name}{' ' + user.callsign if user.callsign else ''}: "
            f"{when.day(max(a.expires_on for a in items))}"
        )
        sent0 += 1
    summaries = 0
    approvals_link = site + reverse("approvals")
    for rows, expired in ((due_summary, False), (expired_summary, True)):
        if not rows:
            continue
        for ap in approvers():
            send(
                "agreement.expiry_summary",
                ap,
                "agreement",
                {
                    "count": len(rows),
                    "expired": expired,
                    "days": notice_days,
                    # the window's last day, not anyone's expiry; kept for a club's own wording
                    "expires": today + dt.timedelta(days=notice_days),
                    "members": rows,
                    "link": approvals_link,
                },
                link=approvals_link,
            )
            summaries += 1
    return {
        "expired": expired_now,
        "superseded": superseded,
        "notices_30": sent30,
        "notices_expiry": sent0,
        "summaries": summaries,
    }


def credential_choices() -> list[tuple[str, str]]:
    """The club's credentials, to choose from. A removed one keeps its CredentialType row, since
    signatures point at it, so the rows are not the list."""
    return [(c["key"], c.get("label", c["key"])) for c in setting("credential_types", []) or []]


def club_credential_types():
    """The CredentialType rows still on the club's list, to offer as choices."""
    return CredentialType.objects.filter(key__in=[k for k, _ in credential_choices()]).order_by(
        "label"
    )


def sync_credential_types(rows) -> None:
    """Create or update a CredentialType for every entry of the `credential_types` setting
    (FR-18), whether it came from the configuration or the credentials page (A56). An entry
    taken off the list keeps its row: agreements and signatures point at it."""
    for row in rows or []:
        CredentialType.objects.update_or_create(
            key=row["key"],
            defaults={
                "label": row.get("label", row["key"]),
                "established_by": row.get("established_by", "agreement"),
                "graded": bool(row.get("graded", False)),
                "default_expiry": row.get("default_expiry", "one_year"),
            },
        )


def publish_agreement(
    *,
    key: str,
    credential,
    title: str,
    audience: list,
    html: str,
    source: str = "import",
    resign_by: dt.date | None = None,
    actor=None,
) -> tuple[AgreementTemplate, bool]:
    """Publish an agreement's text (FR-21, FR-30). Versions go by content hash: unchanged text
    only updates the title and audience; changed text becomes a new current version, and signed
    records keep the version they signed. `resign_by` applies to a new version after the first.
    Returns the current version and whether it is new. The caller sanitises `html`."""
    digest = hashlib.sha256(html.encode("utf-8")).hexdigest()
    current = AgreementTemplate.objects.filter(key=key, is_current=True).first()
    if current and current.content_hash == digest:
        before = {"title": current.title, "audience": current.audience}
        current.title, current.audience = title, audience
        current.save(update_fields=["title", "audience"])
        if actor is not None and before != {"title": title, "audience": audience}:
            record(
                actor,
                "agreement.edited",
                current,
                before=before,
                after={"title": title, "audience": audience},
            )
        return current, False
    version = (current.version + 1) if current else 1
    if current:
        current.is_current = False
        current.save(update_fields=["is_current"])
    template = AgreementTemplate.objects.create(
        key=key,
        credential=credential,
        title=title,
        audience=audience,
        version=version,
        content_hash=digest,
        html=html,
        effective_date=timezone.now().date(),
        is_current=True,
        resign_by=resign_by if version > 1 else None,
        source=source,
    )
    if actor is not None:
        record(
            actor,
            "agreement.published",
            template,
            after={"key": key, "version": version, "resign_by": str(template.resign_by or "")},
        )
    return template, True


def revoke(actor, agreement: SignedAgreement, reason: str) -> SignedAgreement:
    """FR-29: an approver withdraws an approval; the member is told; the slots that depended on
    it read *Needs* on the next roster view and the warnings job picks them up."""
    from django.conf import settings as dj
    from django.urls import reverse

    from apps.comms.services import send

    agreement.state = SignedAgreement.State.REVOKED
    agreement.decision_reason = reason
    agreement.revoked_at = timezone.now()
    agreement.save(update_fields=["state", "decision_reason", "revoked_at"])
    record(actor, "agreement.revoked", agreement, after={"reason": reason})
    log_decision(agreement, CredentialDecision.Action.REVOKED, actor, note=reason)
    send(
        "agreement.revoked",
        agreement.user,
        "agreement",
        {
            "title": agreement.template.title if agreement.template else agreement.credential.label,
            "approver": actor.full_name,
            "reason": reason,
            "link": dj.SITE_URL + reverse("agreements"),
        },
        link=dj.SITE_URL + reverse("agreements"),
    )
    return agreement


# ------------------------------------------------------- shared password rotation (FR-34) ---


def rotate_shared_secret(actor, plaintext: str, effective_date: dt.date) -> dict:
    """FR-32, FR-34: set the password and tell every member with current computer access; tell
    the sysadmin which former viewers no longer hold access, since cutting them off is the point."""
    from django.conf import settings as dj
    from django.urls import reverse

    from apps.accounts.models import User
    from apps.comms.services import send
    from apps.ops.models import AuditLog

    today = timezone.now().date()
    previous_viewers = set(
        AuditLog.objects.filter(action="shared_secret.viewed")
        .exclude(actor__isnull=True)
        .values_list("actor_id", flat=True)
    )
    set_shared_secret(actor, plaintext, effective_date)
    link = dj.SITE_URL + reverse("computer_password")
    members = list(User.objects.with_access())
    held = held_agreements([u.pk for u in members] + list(previous_viewers))
    current = [u for u in members if holds_in(held, u.pk, "it_access", today)]
    for u in current:
        send(
            "password.rotated",
            u,
            "security",
            {"effective": effective_date, "link": link},
            link=link,
            queued=True,  # one request writing to every holder: outbox:send delivers (A33)
        )
    former = [
        u.full_name + (f" {u.callsign}" if u.callsign else "")
        for u in User.objects.filter(pk__in=previous_viewers)
        if not holds_in(held, u.pk, "it_access", today)
    ]
    # To whoever rotated it and to the sysadmins, who act on it on the computers (FR-34).
    readers = {actor, *User.objects.filter(is_superuser=True, is_active=True)}
    for reader in readers:
        send(
            "password.rotation_summary",
            reader,
            "security",
            {
                "effective": effective_date,
                "notified": len(current),
                "cut_off": len(former),
                "former": former,
            },
        )
    return {"notified": len(current), "former": former}


# ------------------------------------------------------------- signed agreement PDF (FR-23) ---


# Raise this whenever the rendered document changes, so every stored file is rebuilt the next
# time it is asked for. 1: the standing band, the record of decisions, and the watermark.
# 2: dates in UTC, the signer as they signed, and the title in the footer made safe.
PDF_RENDER_VERSION = 2


# A list item whose whole content is one paragraph. PDF/UA-1 (7.2-20) lets a list item hold only
# a label and a body, and WeasyPrint tags the <p> as a third child, so the PDF failed validation
# wherever the agreement text wraps its items in paragraphs, as a club's own text may.
_LONE_P_ITEM = re.compile(
    r"(<li\b[^>]*>)\s*<p\b[^>]*>((?:(?!</?p\b).)*?)</p>\s*(</li>)", re.IGNORECASE | re.DOTALL
)


def pdf_list_items(html: str) -> str:
    """The HTML for the PDF with a lone paragraph in a list item unwrapped. Presentation only:
    the stored text, and the hash of it the PDF prints, are untouched."""
    return _LONE_P_ITEM.sub(r"\1\2\3", html)


def render_agreement_pdf(agreement: SignedAgreement) -> bytes:
    """FR-23, TR-10: the text as signed plus the signature block, as a tagged PDF (PDF/UA-1).
    WeasyPrint is imported here so the web worker pays for it only when a PDF is made."""
    import weasyprint
    from django.template.loader import render_to_string
    from weasyprint.urls import URLFetcher

    # A record's dates are UTC (A38), whoever's request first draws it.
    with timezone.override(dt.UTC):
        html = render_to_string(
            "credentials/agreement_pdf.html",
            {
                "a": agreement,
                "template": agreement.template,
                "club_name": setting("club.name", "the club"),
                # These two are written into CSS strings, in the page's running footer.
                "club_short": _css_text(setting("club.short_name", "the club")),
                "css_title": _css_text(
                    agreement.template.title if agreement.template else agreement.credential.label
                ),
                # The document carries its own standing and how it got there.
                "decisions": list(agreement.decisions.order_by("at", "pk")),
                "built_at": timezone.now(),
                # The watermark's colour, as six hex digits: the template writes it into an SVG
                # background, where a "#" would have to be escaped anyway.
                "watermark": ""
                if agreement.state == SignedAgreement.State.SIGNED
                else watermark_background(
                    agreement.get_state_display().upper(),
                    {
                        "approved": "1b6e3a",
                        "revoked": "9b1c1c",
                        "declined": "8a5a00",
                        "expired": "8a5a00",
                    }.get(agreement.state, "555555"),
                ),
                "watermark_color": {
                    "approved": "1b6e3a",
                    "revoked": "9b1c1c",
                    "declined": "8a5a00",
                    "expired": "8a5a00",
                }.get(agreement.state, "555555"),
            },
        )
    # The page carries everything it draws as data: URLs, so nothing else is ever fetched, from
    # the network or the server's files, whatever a title manages to put into the CSS.
    return weasyprint.HTML(
        string=pdf_list_items(html),
        base_url="/",
        url_fetcher=URLFetcher(allowed_protocols={"data"}),
    ).write_pdf(pdf_variant="pdf/ua-1", pdf_tags=True)


def _css_text(value) -> str:
    """Text for inside a CSS string: a line break or other control character there ends the
    string, and what follows is read as CSS."""
    return re.sub(r"[\x00-\x1f\x7f]", " ", str(value or ""))


# --------------------------------------------------------------------- watermark ---
# The document's standing, drawn across the page, and the club's seal behind it.
#
# Drawn as vector graphics, with the club's own seal behind it.
#
# The first attempt used rotated HTML text and the second an SVG <text>; this renderer draws
# both as text, so "APPROVED" went into the text layer one glyph at a time and threaded itself
# through the signature block for anyone extracting or narrating the file. Glyph **outlines**
# carry no text at all, and neither does an image, so the whole thing is decorative by
# construction and the word still says what it says to a reader's eye.


@functools.cache
def _word_outline(word: str, size: float) -> tuple[str, float]:
    """The word as one SVG path, plus its width, from the outlines of a real font.

    fontTools comes with the PDF renderer, so this costs no new dependency.
    """
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.ttLib import TTFont

    path = _watermark_font()
    if not path:
        return "", 0.0
    font = TTFont(path, fontNumber=0, lazy=True)
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    scale = size / font["head"].unitsPerEm
    parts, x = [], 0.0
    for ch in word:
        name = cmap.get(ord(ch))
        if name is None:
            x += size * 0.4
            continue
        pen = SVGPathPen(glyphs)
        glyphs[name].draw(pen)
        d = pen.getCommands()
        if d:
            parts.append(f'<path d="{d}" transform="translate({x / scale:.1f} 0)"/>')
        x += glyphs[name].width * scale
    font.close()
    if not parts:
        return "", 0.0
    # The glyph box grows downward in font space, so the group is flipped and scaled at once.
    inner = "".join(parts)
    return f'<g transform="scale({scale:.5f} -{scale:.5f})">{inner}</g>', x


def _watermark_font() -> str:
    """A bold sans font on this machine, asked of fontconfig rather than guessed at."""
    import shutil
    import subprocess

    fc_match = shutil.which("fc-match")
    if not fc_match:
        return ""
    try:
        out = subprocess.run(  # noqa: S603 - fontconfig's own binary, resolved by which()
            [fc_match, "-f", "%{file}", "DejaVu Sans:bold"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        ).stdout.strip()
    except Exception:  # noqa: BLE001 - a watermark is never worth failing a document for
        return ""
    return out if out.endswith((".ttf", ".otf", ".ttc")) else ""


def _seal_data_uri() -> str:
    """The club's own mark, as a data URI, or nothing if the club has not set one."""
    import base64
    import mimetypes
    from pathlib import Path

    from django.contrib.staticfiles import finders

    for key in ("branding.logo_monochrome", "branding.logo"):
        name = setting(key, "") or ""
        if not name:
            continue
        name = str(name)
        if name.startswith("media/"):  # uploaded on Settings, kept under MEDIA_ROOT
            path = Path(settings.MEDIA_ROOT) / name.removeprefix("media/")
            found = str(path) if path.is_file() else None
        else:
            found = finders.find(normalise_static_path(name))
        if not found:
            continue
        kind = mimetypes.guess_type(found)[0] or "image/png"
        if kind == "image/svg+xml":
            continue  # nesting an SVG inside an SVG is not worth the escaping
        data = base64.b64encode(Path(found).read_bytes()).decode("ascii")
        return f"data:{kind};base64,{data}"
    return ""


def watermark_background(word: str, color: str) -> str:
    """A `background-image` value: the club's seal, and the standing across it. Only the word's
    outline is cached: the seal is read each time, so a new logo is in the next PDF.

    Returns an empty string where neither can be drawn, and the page simply has no watermark.
    """
    w, h = 720.0, 900.0
    outline, width = _word_outline(word, 132.0)
    seal = _seal_data_uri()
    layers = []
    if seal:
        side = 480.0
        layers.append(
            f'<image href="{seal}" x="{(w - side) / 2:.0f}" y="{(h - side) / 2:.0f}" '
            f'width="{side:.0f}" height="{side:.0f}" opacity="0.08"/>'
        )
    if outline:
        x = (w - width) / 2
        y = h / 2 + 30
        layers.append(
            f'<g transform="rotate(-22 {w / 2:.0f} {h / 2:.0f}) translate({x:.1f} {y:.1f})" '
            f'fill="#{color}" fill-opacity="0.11">{outline}</g>'
        )
    if not layers:
        return ""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w:.0f}" height="{h:.0f}">{"".join(layers)}</svg>'
    )
    # Base64 rather than percent-escaping: a raw SVG in a CSS url() has to survive the CSS
    # tokenizer as well as the URL parser, and it did not — WeasyPrint reported "Stop token
    # reached before {} block" and drew nothing. Base64 is [A-Za-z0-9+/=] and has no opinions.
    import base64 as _b64

    encoded = _b64.b64encode(svg.encode("utf-8")).decode("ascii")
    # No quotes around it: base64 needs none, and a template's autoescaping turned them into
    # &#x27; so the renderer went looking for a file of that name.
    return f"url(data:image/svg+xml;base64,{encoded})"


def agreement_pdf_name(agreement: SignedAgreement) -> str:
    """What the file is called when somebody downloads it.

    Surname, first name, callsign, the expiry it carries, and which agreement it is.
    "agreement-6-v2.pdf" said none of that in a folder of them.

        Nitkowski_Gregory_N2BSA_exp20270901_station_access.pdf

    A segment with nothing to say is left out rather than written empty: an agreement with no
    expiry yet has no `exp` part, and a member with no callsign has no callsign part.
    """
    import re

    def clean(value: str) -> str:
        # Keep the case as it is stored: a name is written the way its owner writes it.
        return re.sub(r"[^A-Za-z0-9]+", "", value or "")

    user = agreement.user
    bits = [
        clean(user.last_name),
        clean(user.first_name),
        clean(user.callsign).upper(),
        f"exp{agreement.expires_on:%Y%m%d}" if agreement.expires_on else "",
        re.sub(r"[^A-Za-z0-9]+", "_", agreement.credential.key or "agreement").strip("_"),
    ]
    stem = "_".join(b for b in bits if b) or f"agreement_{agreement.pk}"
    return f"{stem}.pdf"


def store_agreement_pdf(agreement: SignedAgreement) -> None:
    """Render and attach the PDF; re-rendered on approval so the approval block is in it."""
    from django.core.files.base import ContentFile

    data = render_agreement_pdf(agreement)
    name = agreement_pdf_name(agreement)
    if agreement.pdf:
        agreement.pdf.delete(save=False)
    agreement.pdf.save(name, ContentFile(data), save=False)
    agreement.pdf_built_at = timezone.now()
    agreement.pdf_render_version = PDF_RENDER_VERSION
    agreement.save(update_fields=["pdf", "pdf_built_at", "pdf_render_version"])
