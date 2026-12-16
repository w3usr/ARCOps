"""Phase 4: shared password page and rotation (FR-32, FR-34, FR-90), agreement expiry notices and
summaries (FR-28), revocation (FR-29), re-sign policy on a new version (FR-30), the signed PDF
(FR-23), access rosters (FR-31, FR-84), participation (FR-86), and the member roster (FR-87)."""

import datetime as dt

import pytest
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import Client
from django.utils import timezone

from apps.accounts.models import User
from apps.comms.models import Outbox
from apps.credentials.models import AgreementTemplate, CredentialType, SignedAgreement
from apps.credentials.services import agreement_expiry_run, approve, default_expiry
from apps.ops.models import AuditLog, ClubSetting

pytestmark = pytest.mark.django_db


def _user(email, level="member", position="", **kw):
    u = User.objects.create_user(email, "pw-Testing-123", **kw)
    if level == "sysadmin":  # a sysadmin is a superuser, not a member of a group
        u.is_superuser = True
    else:
        u.groups.set(Group.objects.filter(name=level))
    u.club_position = position
    u.category = kw.get("category", "student")
    u.save()
    return u


def _setup():
    ClubSetting.objects.update_or_create(
        key="club_positions",
        defaults={"value": [{"key": "advisor", "label": "Advisor"}]},
    )
    ClubSetting.objects.update_or_create(key="club.short_name", defaults={"value": "Test ARC"})
    st, _ = CredentialType.objects.get_or_create(
        key="station_access", defaults={"label": "Station access", "established_by": "agreement"}
    )
    it, _ = CredentialType.objects.get_or_create(
        key="it_access", defaults={"label": "Computer access", "established_by": "agreement"}
    )
    t_st = AgreementTemplate.objects.create(
        key="sa",
        credential=st,
        title="Station Agreement",
        audience=["student"],
        version=1,
        content_hash="h1",
        html="<h1>Station</h1><p>Rules.</p>",
        effective_date="2026-01-01",
        is_current=True,
    )
    t_it = AgreementTemplate.objects.create(
        key="it",
        credential=it,
        title="Computer Agreement",
        audience=["student"],
        version=1,
        content_hash="h2",
        html="<h1>Computer</h1><p>Rules.</p>",
        effective_date="2026-01-01",
        is_current=True,
    )
    return st, it, t_st, t_it


def _confirmed(client, password="pw-Testing-123"):
    """Go through Confirm Access, as a person does: the page that shows the shared password
    asks for it every time, and is satisfied by a password or a passkey (§2.6). The page asks
    first: a confirmation counts only after the act asked for it."""
    client.get("/credentials/computer-password/")
    client.post(
        "/accounts/reauthenticate/",
        {"password": password, "next": "/credentials/computer-password/"},
    )
    return client


def _approved(user, template, expires):
    return SignedAgreement.objects.create(
        user=user,
        template=template,
        credential=template.credential,
        signer_name=user.full_name,
        content_hash=template.content_hash,
        state="approved",
        expires_on=expires,
        approved_at=timezone.now(),
    )


def test_expiry_notices_bundle_agreements_and_summarise_to_approvers():
    st, it, t_st, t_it = _setup()
    adv = _user("adv@example.org", "advisor", "advisor", first_name="Ad", last_name="Visor")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member", callsign="N0MEM")
    today = timezone.now().date()
    _approved(mem, t_st, today + dt.timedelta(days=20))
    _approved(mem, t_it, today + dt.timedelta(days=20))
    r = agreement_expiry_run()
    assert r["notices_30"] == 1 and r["summaries"] == 1
    m = Outbox.objects.get(user=mem, category="agreement")
    assert (
        "expire" in m.subject
        and "Station Agreement" in m.body_html
        and "Computer Agreement" in m.body_html
    )
    s = Outbox.objects.get(user=adv, category="agreement")
    assert "1 member(s)" in s.subject and "Mo Member N0MEM" in s.body_html
    # the window, not its last day as if it were everyone's expiry; the link named for where it
    # goes
    assert s.subject == "1 member(s) with agreements expiring within 30 days"
    assert "expire within the next 30 days" in s.body_html and ">Open Approvals<" in s.body_html
    assert agreement_expiry_run()["notices_30"] == 0  # once
    # on the day: expired and told
    SignedAgreement.objects.filter(user=mem).update(expires_on=today - dt.timedelta(days=1))
    r = agreement_expiry_run()
    assert r["expired"] == 2 and r["notices_expiry"] == 1
    assert Outbox.objects.filter(user=mem, subject__contains="expired today").exists()
    call_command("agreements_expiry")
    # A rehearsal with --now moves expiry too, not only the notices
    other = _user("rehearse@example.org", first_name="Re", last_name="Hearse")
    _approved(other, t_st, today + dt.timedelta(days=12))
    assert agreement_expiry_run(timezone.now() + dt.timedelta(days=14))["expired"] == 1


def test_resign_by_on_a_new_version_expires_old_approvals_and_the_page_says_so():
    st, it, t_st, t_it = _setup()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    a = _approved(mem, t_st, timezone.now().date() + dt.timedelta(days=300))
    t_st.is_current = False
    t_st.save()
    v2 = AgreementTemplate.objects.create(
        key="sa",
        credential=st,
        title="Station Agreement",
        audience=["student"],
        version=2,
        content_hash="h1b",
        html="<h1>Station v2</h1>",
        effective_date="2026-09-01",
        is_current=True,
        resign_by=timezone.now().date() + dt.timedelta(days=10),
    )
    c = Client()
    c.force_login(mem)
    if mem.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    body = c.get("/credentials/agreements/").content.decode()
    assert (
        "you signed version 1; version 2 is current and must be re-signed by" in body
        and "Sign" in body
    )
    assert agreement_expiry_run()["superseded"] == 0
    today = timezone.now().date()
    v2.resign_by = today  # valid through the re-sign date itself
    v2.save()
    assert agreement_expiry_run()["superseded"] == 0
    v2.resign_by = today - dt.timedelta(days=1)
    v2.save()
    assert agreement_expiry_run()["superseded"] == 1
    a.refresh_from_db()
    assert a.state == "expired" and "superseded by version 2" in a.decision_reason
    # It ended on the re-sign date, and the member was told, as for any expiry.
    assert a.expires_on == v2.resign_by and a.notice_expiry_sent_on == today


def test_a_re_sign_date_ahead_is_warned_of_like_any_expiry_and_expires_nobody_early():
    st, it, t_st, t_it = _setup()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member", callsign="N0MEM")
    today = timezone.now().date()
    resign = today + dt.timedelta(days=10)
    far = _approved(mem, t_st, today + dt.timedelta(days=300))
    sooner = _approved(mem, t_it, today + dt.timedelta(days=4))  # already ends before any re-sign
    t_st.is_current = False
    t_st.save()
    AgreementTemplate.objects.create(
        key="sa",
        credential=st,
        title="Station Agreement",
        audience=["student"],
        version=2,
        content_hash="h1b",
        html="<h1>Station v2</h1>",
        effective_date="2026-09-01",
        is_current=True,
        resign_by=resign,
    )
    r = agreement_expiry_run()
    assert r["superseded"] == 0 and r["expired"] == 0
    far.refresh_from_db()
    sooner.refresh_from_db()
    # still approved and valid through the re-sign date, which is now the date it ends
    assert far.state == "approved" and far.expires_on == resign
    assert sooner.state == "approved" and sooner.expires_on == today + dt.timedelta(days=4)
    # the member was told once, in the 30-day notice that covers both agreements
    assert r["notices_30"] == 1
    assert agreement_expiry_run()["notices_30"] == 0
    # and the re-sign date itself, then the day after, behave as before
    assert agreement_expiry_run(timezone.now() + dt.timedelta(days=10))["expired"] == 1  # `sooner`
    r = agreement_expiry_run(timezone.now() + dt.timedelta(days=11))
    assert r["superseded"] == 1
    far.refresh_from_db()
    assert far.state == "expired" and far.expires_on == resign


def test_the_access_roster_lists_only_accounts_that_hold_access_now():
    """FR-31, FR-118: a suspended, archived or deleted member's approved agreement is not station
    access held now, on the page or in the CSV."""
    from apps.accounts.services import archive_member, delete_account, suspend

    st, it, t_st, t_it = _setup()
    adv = _user("adv@example.org", "advisor", "advisor", first_name="Ad", last_name="Visor")
    sys = _user("root@example.org", "sysadmin", first_name="Sy", last_name="S")
    today = timezone.now().date()
    people = {}
    for call in ("N0KEP", "N0SUS", "N0ARC", "N0DEL"):
        u = _user(f"{call.lower()}@example.org", first_name=call, last_name="T", callsign=call)
        _approved(u, t_st, today + dt.timedelta(days=200))
        people[call] = u
    suspend(sys, people["N0SUS"], "testing")
    archive_member(sys, people["N0ARC"], "testing")
    delete_account(sys, people["N0DEL"], "testing")
    c = Client()
    c.force_login(adv)
    page = c.get("/credentials/access-rosters/").content.decode()
    sheet = c.get("/credentials/access-rosters/?format=csv").content.decode()
    for text in (page, sheet):
        assert "N0KEP" in text
        assert "N0SUS" not in text and "N0ARC" not in text and "Deleted" not in text


def test_revoke_tells_the_member_and_access_rosters_filter_and_export():
    st, it, t_st, t_it = _setup()
    adv = _user("adv@example.org", "advisor", "advisor", first_name="Ad", last_name="Visor")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member", callsign="N0MEM")
    today = timezone.now().date()
    a = _approved(mem, t_st, today + dt.timedelta(days=20))
    _approved(mem, t_it, today + dt.timedelta(days=200))
    c = Client()
    c.force_login(adv)
    if adv.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    body = c.get("/credentials/access-rosters/").content.decode()
    # First, Last and Callsign are columns of their own.
    assert body.count(">Member</a>") == 2 and body.count(">N0MEM<") == 2
    assert "Revoke" in body
    # The credential opens what they signed, for somebody who may read it.
    assert f"/credentials/agreements/{a.pk}/pdf/" in body

    body = c.get("/credentials/access-rosters/?expiring=30").content.decode()
    assert body.count(">N0MEM<") == 1, "the expiry bucket narrows it"

    # Contact details are on the roster, and the Status panel opens on Active.
    body = c.get("/credentials/access-rosters/").content.decode()
    assert "Institution email" in body and "Personal email" in body and "Phone" in body
    assert "Days</a>" not in body, "the Days column is gone"
    assert "mem@example.org" in body
    lapsed = _approved(mem, t_st, today - dt.timedelta(days=5))
    lapsed.state = "expired"
    lapsed.save(update_fields=["state"])
    body = c.get("/credentials/access-rosters/").content.decode()
    assert "Expired" not in body.split("<tbody>")[1], "Active only, until asked otherwise"
    body = c.get("/credentials/access-rosters/?status=expired").content.decode()
    assert "Expired" in body.split("<tbody>")[1]
    body = c.get("/credentials/access-rosters/?status=active&status=expired").content.decode()
    assert "Expired" in body and body.count(">N0MEM<") == 3
    body = c.get("/credentials/access-rosters/?credential=it_access").content.decode()
    assert body.count(">N0MEM<") == 1 and "Computer access" in body
    body = c.get("/credentials/access-rosters/?q=N0MEM").content.decode()
    assert body.count(">N0MEM<") == 2
    body = c.get("/credentials/access-rosters/?q=nobody-by-that-name").content.decode()
    assert ">N0MEM<" not in body and "Show everyone who holds access" in body

    # Every column sorts, and the link back carries the narrowing with it.
    body = c.get("/credentials/access-rosters/?credential=it_access&sort=callsign").content.decode()
    assert "credential=it_access" in body and "sort=first" in body
    first = c.get("/credentials/access-rosters/?sort=expires&dir=asc").content.decode()
    last = c.get("/credentials/access-rosters/?sort=expires&dir=desc").content.decode()
    assert first != last, "reversing a column reverses the page"

    csv_body = c.get("/credentials/access-rosters/?format=csv").content.decode()
    assert (
        "Station access" in csv_body
        and "Computer access" in csv_body
        and AuditLog.objects.filter(action="report.access_rosters_exported").exists()
    )
    # The download is what is on the screen: it follows the filters.
    narrowed = c.get(
        "/credentials/access-rosters/?credential=it_access&format=csv"
    ).content.decode()
    assert "Computer access" in narrowed and "Station access" not in narrowed
    r = c.post(
        f"/credentials/agreements/{a.pk}/revoke/",
        {"reason": "left the club", "next": "/credentials/access-rosters/"},
    )
    assert r.status_code == 302
    a.refresh_from_db()
    assert a.state == "revoked" and a.revoked_at
    m = Outbox.objects.get(user=mem, subject__startswith="Revoked")
    assert "left the club" in m.body_html
    c.force_login(mem)
    if mem.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    assert c.get("/credentials/access-rosters/").status_code == 404


def test_signed_pdf_is_rendered_stored_and_downloadable_by_signer_and_approver(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    st, it, t_st, t_it = _setup()
    adv = _user("adv@example.org", "advisor", "advisor", first_name="Ad", last_name="Visor")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    other = _user("o@example.org", first_name="Ot", last_name="Her")
    c = Client()
    c.force_login(mem)
    if mem.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    c.post(f"/credentials/agreements/{t_st.pk}/sign/", {"affirm": "on", "signer_name": "Mo Member"})
    a = SignedAgreement.objects.get(user=mem)
    assert a.pdf and a.pdf.size > 1000
    r = c.get(f"/credentials/agreements/{a.pk}/pdf/")
    assert r.status_code == 200 and r["Content-Type"] == "application/pdf"
    pdf = b"".join(r.streaming_content)
    assert pdf.startswith(b"%PDF") and len(pdf) > 1000  # tagging is asked of WeasyPrint (pdf/ua-1)
    approve(adv, a)
    a.refresh_from_db()
    assert a.pdf.size > 1000
    c.force_login(adv)
    if adv.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    assert c.get(f"/credentials/agreements/{a.pk}/pdf/").status_code == 200
    c.force_login(other)
    if other.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    assert c.get(f"/credentials/agreements/{a.pk}/pdf/").status_code == 404
    body = Client()
    body.force_login(mem)
    if mem.is_superuser:
        session = body.session  # acting at the raised level
        session["acting_view"] = "sysadmin"
        session.save()
    assert "Open what you signed" in body.get("/credentials/agreements/").content.decode()


def test_password_manage_rotates_and_notifies_current_holders_and_lists_former_viewers(settings):
    from cryptography.fernet import Fernet

    settings.FIELD_ENCRYPTION_KEY = Fernet.generate_key().decode()
    st, it, t_st, t_it = _setup()
    sysadmin = _user("s@example.org", "sysadmin", first_name="Sys", last_name="Admin")
    holder = _user("h@example.org", first_name="Ho", last_name="Lder")
    former = _user("f@example.org", first_name="For", last_name="Mer")
    today = timezone.now().date()
    _approved(holder, t_it, today + dt.timedelta(days=200))
    AuditLog.objects.create(actor=former, actor_label=str(former), action="shared_secret.viewed")
    c = Client()
    c.force_login(holder)
    if holder.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    assert c.get("/credentials/computer-password/manage/").status_code == 404
    c.force_login(sysadmin)
    if sysadmin.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    r = c.post(
        "/credentials/computer-password/manage/",
        {
            "password": "c0rrect-horse",
            "password2": "c0rrect-horse",
            "effective_date": today.isoformat(),
        },
    )
    assert r.status_code == 302
    assert Outbox.objects.filter(
        user=holder, category="security", subject__contains="password has changed"
    ).exists()
    summary = Outbox.objects.get(user=sysadmin, category="security")
    assert "1 told, 1 former holder" in summary.subject and "For Mer" in summary.body_html
    assert not Outbox.objects.filter(user=former).exists()
    c.force_login(holder)
    if holder.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    # Confirm Access guards it, and the proof is spent on one view of it.
    assert c.get("/credentials/computer-password/")["Location"].startswith(
        "/accounts/reauthenticate/"
    )
    r = _confirmed(c).get("/credentials/computer-password/")
    assert b"c0rrect-horse" in r.content
    assert c.get("/credentials/computer-password/")["Location"].startswith(
        "/accounts/reauthenticate/"
    ), "a reload asks again"


def test_member_roster_filters_graduated_and_audits_contact_export():
    _setup()
    off = _user("off@example.org", "officer", first_name="An", last_name="Officer")
    grad = _user("g@example.org", first_name="Gra", last_name="Duate")
    grad.graduation_semester, grad.graduation_year, grad.student_level = (
        "spring",
        2024,
        "undergraduate",
    )
    grad.save()
    cur = _user("c@example.org", first_name="Cur", last_name="Rent")
    cur.graduation_semester, cur.graduation_year = "spring", 2030
    cur.save()
    c = Client()
    c.force_login(off)
    if off.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    body = c.get("/members/roster/").content.decode()
    assert "Gra Duate" in body and "Cur Rent" in body and "past graduation" in body
    body = c.get("/members/roster/?graduated=1").content.decode()
    assert "Gra Duate" in body and "Cur Rent" not in body
    plain = c.get("/members/roster/?format=csv").content.decode()
    assert "g@example.org" not in plain
    contacts = c.get("/members/roster/?format=csv&contacts=1").content.decode()
    assert "g@example.org" in contacts
    rows = AuditLog.objects.filter(action="report.member_roster_exported").order_by("at")
    assert rows.count() == 2 and rows.last().after["contacts"] is True
    c.force_login(cur)
    if cur.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    assert c.get("/members/roster/").status_code == 404


def test_the_advisor_reaches_the_computer_password_from_the_sidebar(settings):
    """FR-32: the page that sets the station password has a way in from the sidebar, for the
    faculty advisor and above, not only a typed address.

    The advisor answers to the University for station access, so the password is theirs, and
    Advisor tools is where it belongs: an officer holds neither the link nor the page.
    """
    from cryptography.fernet import Fernet

    settings.FIELD_ENCRYPTION_KEY = Fernet.generate_key().decode()
    call_command("club_import")
    advisor = _user("adv@example.org", "advisor", category="faculty")
    officer = _user("off2@example.org", "officer")

    c = Client()
    c.force_login(advisor)
    home = c.get("/").content.decode()
    # "Set the computer password" is the advisor's entry; a member's own entry, for reading it,
    # says "Computer password" and is a different page.
    assert "Set the computer password" in home
    assert "/credentials/computer-password/manage/" in home
    assert c.get("/credentials/computer-password/manage/").status_code == 200

    c.force_login(officer)
    home = c.get("/").content.decode()
    assert "Set the computer password" not in home
    assert "/credentials/computer-password/manage/" not in home
    assert c.get("/credentials/computer-password/manage/").status_code == 404


def test_the_approvals_page_carries_the_pdf_the_badge_and_a_way_back_from_a_decline():
    """Approvals: a badge on its navigation item counting what needs approval, Approve and
    Decline on one line, a link to the signed PDF, and a way to approve after a decline."""
    call_command("club_import")
    st, it, t_st, t_it = _setup()
    advisor = _user("adv3@example.org", "advisor", category="faculty")
    member = _user("mem3@example.org")
    signed = SignedAgreement.objects.create(
        user=member,
        template=t_st,
        credential=st,
        signer_name="Mem Ber",
        state=SignedAgreement.State.SIGNED,
    )

    c = Client()
    c.force_login(advisor)
    page = c.get("/credentials/approvals/").content.decode()
    assert f"/credentials/agreements/{signed.pk}/pdf/" in page  # what they signed, to read
    assert "decide-row" in page  # Approve and Decline on one row
    assert "1 waiting for approval" in page  # the sidebar badge, on every page

    # An accidental decline is not the member's to undo by signing again.
    c.post(
        f"/credentials/approvals/{signed.pk}/decide/",
        {"decision": "decline", "reason": "wrong button"},
    )
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.DECLINED
    page = c.get("/credentials/approvals/").content.decode()
    assert "Reverse this decision" in page and "wrong button" in page
    assert "1 waiting for approval" not in page  # the badge counts what is waiting, not this

    # A reversal says why: without a reason it is refused and nothing changes.
    c.post(f"/credentials/approvals/{signed.pk}/decide/", {"decision": "approve"})
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.DECLINED
    c.post(
        f"/credentials/approvals/{signed.pk}/decide/",
        {"decision": "approve", "reversal_reason": "mis-click; the signature was in order"},
    )
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.APPROVED
    assert signed.decision_reason == ""  # the reason it was declined for no longer describes it
    assert signed.expires_on and signed.approver == advisor

    # Declining something already declined says so rather than recording it twice.
    other = SignedAgreement.objects.create(
        user=member,
        template=t_it,
        credential=it,
        signer_name="Mem Ber",
        state=SignedAgreement.State.DECLINED,
    )
    c.post(f"/credentials/approvals/{other.pk}/decide/", {"decision": "decline", "reason": "no"})
    other.refresh_from_db()
    assert other.state == SignedAgreement.State.DECLINED and other.decision_reason == ""


def test_approving_sets_the_expiry_given_and_an_old_decline_stands():
    """FR-25: approve, setting an expiration date (the default filled in, tagged Club default);
    a decline is reversed only while it is recent, thirty days."""
    call_command("club_import")
    st, _, t_st, _ = _setup()
    advisor = _user("adv4@example.org", "advisor", category="faculty")
    signed = SignedAgreement.objects.create(
        user=_user("mem4@example.org"),
        template=t_st,
        credential=st,
        signer_name="Mem Ber",
        state=SignedAgreement.State.SIGNED,
    )
    c = Client()
    c.force_login(advisor)
    page = c.get("/credentials/approvals/").content.decode()
    default = default_expiry(timezone.now().date(), st.default_expiry)
    assert f'name="expires_on" value="{default:%Y-%m-%d}"' in page and "Club default" in page
    url = f"/credentials/approvals/{signed.pk}/decide/"
    today = timezone.now().date().isoformat()
    r = c.post(url, {"decision": "approve", "expires_on": today}, follow=True)
    assert "a date after today" in r.content.decode()
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.SIGNED
    c.post(url, {"decision": "approve", "expires_on": "2030-01-01"})
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.APPROVED
    assert signed.expires_on == dt.date(2030, 1, 1)

    declined = SignedAgreement.objects.create(
        user=_user("mem5@example.org"),
        template=t_st,
        credential=st,
        signer_name="Mem Five",
        state=SignedAgreement.State.DECLINED,
        approver=advisor,
        approved_at=timezone.now() - dt.timedelta(days=40),
    )
    url = f"/credentials/approvals/{declined.pk}/decide/"
    reverse = {"decision": "approve", "reversal_reason": "a slip"}
    r = c.post(url, reverse, follow=True)
    assert "more than 30 days old, so it stands" in r.content.decode()
    declined.refresh_from_db()
    assert declined.state == SignedAgreement.State.DECLINED
    SignedAgreement.objects.filter(pk=declined.pk).update(
        approved_at=timezone.now() - dt.timedelta(days=10)
    )
    c.post(url, reverse)
    declined.refresh_from_db()
    assert declined.state == SignedAgreement.State.APPROVED and declined.expires_on == default


def test_the_badge_and_the_declined_list_are_only_for_somebody_who_may_approve():
    call_command("club_import")
    st, _it, t_st, _t_it = _setup()
    officer = _user("off3@example.org", "officer")
    member = _user("mem4@example.org")
    SignedAgreement.objects.create(
        user=member,
        template=t_st,
        credential=st,
        signer_name="Mem Ber",
        state=SignedAgreement.State.SIGNED,
    )
    c = Client()
    c.force_login(officer)
    home = c.get("/").content.decode()
    assert "waiting for approval" not in home
    assert c.get("/credentials/approvals/").status_code == 404


def test_a_member_who_holds_computer_access_is_shown_the_way_to_the_password(settings):
    """FR-33: a member granted computer access has a plain way to the page that shows the
    station password, not only the link in the rotation notice."""
    from cryptography.fernet import Fernet

    settings.FIELD_ENCRYPTION_KEY = Fernet.generate_key().decode()
    call_command("club_import")
    st, it, _t_st, t_it = _setup()
    holder = _user("holder@example.org")
    plain = _user("plain@example.org")
    _approved(holder, t_it, timezone.now().date() + dt.timedelta(days=200))

    c = Client()
    c.force_login(holder)
    home = c.get("/").content.decode()
    assert "/credentials/computer-password/" in home and "Computer password" in home
    # and again where the credential was granted
    agreements = c.get("/credentials/agreements/").content.decode()
    assert "See the computer password" in agreements
    assert c.get("/credentials/computer-password/")["Location"].startswith(
        "/accounts/reauthenticate/"
    )

    # Somebody without the credential is offered neither, and the page still refuses them.
    c.force_login(plain)
    home = c.get("/").content.decode()
    assert "/credentials/computer-password/" not in home
    assert "See the computer password" not in c.get("/credentials/agreements/").content.decode()
    assert c.get("/credentials/computer-password/").status_code == 403


def test_the_decision_log_keeps_every_act_and_sorts_narrows_and_exports():
    """FR-25: what has been decided, on the page of the person who decides it, as a log that
    can be searched, filtered and sorted.

    The agreement row carries only the latest decision, so the pair that matters most — a
    decline and the approval that corrected it — would otherwise read as one approval.
    """
    from apps.credentials.models import CredentialDecision
    from apps.credentials.services import agreement_expiry_run, revoke

    call_command("club_import")
    st, it, t_st, t_it = _setup()
    advisor = _user("adv4@example.org", "advisor", category="faculty")
    member = _user("mem5@example.org", first_name="Dee", last_name="Cided", callsign="N0DEC")
    signed = SignedAgreement.objects.create(
        user=member, template=t_st, credential=st, signer_name="Dee Cided"
    )
    c = Client()
    c.force_login(advisor)

    # The queue is a list rather than a card each, and declining opens its reason in place.
    waiting = c.get("/credentials/approvals/").content.decode()
    assert "Decline and tell them" in waiting and "Approve" in waiting
    assert f"/credentials/agreements/{signed.pk}/pdf/" in waiting, "read what they signed"

    c.post(f"/credentials/approvals/{signed.pk}/decide/", {"decision": "decline", "reason": "typo"})
    c.post(
        f"/credentials/approvals/{signed.pk}/decide/",
        {"decision": "approve", "reversal_reason": "mis-click"},
    )
    actions = list(CredentialDecision.objects.order_by("pk").values_list("action", flat=True))
    assert actions == ["declined", "approved_after_decline"], "both, in the order they happened"

    body = c.get("/credentials/approvals/").content.decode()
    assert "Decisions taken" in body
    assert "Approved on reversal" in body and "Declined" in body and "typo" in body
    # The stored key never reaches the reader; only the words do (TR-44). It is allowed in a
    # filter checkbox's value, which is a form value rather than something anybody reads.
    body_rows = body.split("<tbody>")[-1].split("</tbody>")[0]
    assert "approved_after_decline" not in body_rows
    # Newest first, as the page says, until somebody sorts it otherwise.
    assert body_rows.index("Approved on reversal") < body_rows.index("Declined")
    assert 'aria-sort="descending"' in body.split("Decisions taken")[1]

    # Revoking and expiring are decisions too, and each is named rather than counted.
    revoke(advisor, signed, "left the club")
    other = _approved(member, t_it, timezone.now().date() - dt.timedelta(days=1))
    agreement_expiry_run()
    assert CredentialDecision.objects.filter(action="revoked").count() == 1
    assert CredentialDecision.objects.filter(action="expired", agreement=other).count() == 1

    # Narrowing, sorting and the download, on the shared helpers.
    body = c.get("/credentials/approvals/?action=revoked").content.decode()
    log = body.split("Decisions taken")[1]
    assert "left the club" in log and "typo" not in log
    assert "Show them all" not in log

    body = c.get("/credentials/approvals/?q=N0DEC").content.decode()
    assert "N0DEC" in body.split("Decisions taken")[1]
    body = c.get("/credentials/approvals/?q=nobody").content.decode()
    assert "Show them all" in body.split("Decisions taken")[1]

    body = c.get("/credentials/approvals/?action=revoked&sort=member").content.decode()
    assert "action=revoked" in body, "a heading keeps the narrowing"

    csv_body = c.get(
        "/credentials/approvals/?format=csv&report=decisions&action=revoked"
    ).content.decode()
    assert "left the club" in csv_body and "typo" not in csv_body
    assert AuditLog.objects.filter(action="report.decisions_exported").exists()


def test_the_decision_log_is_only_for_somebody_who_may_approve():
    call_command("club_import")
    _setup()
    officer = _user("off4@example.org", "officer")
    c = Client()
    c.force_login(officer)
    assert c.get("/credentials/approvals/").status_code == 404
    assert c.get("/credentials/approvals/?format=csv&report=decisions").status_code == 404


def test_station_and_computer_access_need_an_institution_address_from_anyone():
    """FR-27, widened: an institution address is required first, for the computer agreement as
    well, so everybody granted real access is at least in the institution's own directory.

    It was asked of a community member's station access alone, so a student or a faculty member
    holding only a personal address was approved without one, and so was anybody at all for
    computer access.
    """
    from apps.accounts import addresses
    from apps.ops.models import ClubSetting

    call_command("club_import")
    ClubSetting.objects.update_or_create(
        key="trusted_email_domains", defaults={"value": ["example.edu"]}
    )
    st, it, t_st, t_it = _setup()
    advisor = _user("adv5@example.org", "advisor", category="faculty")
    c = Client()
    c.force_login(advisor)

    # One member per credential: granting one puts an institution address on the account, and
    # the second credential then has no reason to ask again, which is the point of asking.
    for n, template in enumerate((t_st, t_it)):
        # A student, not a community member, and holding only a personal address.
        member = _user(f"nobadge{n}@example.org", first_name="No", last_name=f"Badge{n}")
        addresses.add(member, f"nobadge{n}@example.org", kind="personal", confirmed=True)
        signed = SignedAgreement.objects.create(
            user=member, template=template, credential=template.credential, signer_name="No Badge"
        )
        body = c.get("/credentials/approvals/").content.decode()
        assert "cannot be approved until the applicant has a confirmed" in body, (
            template.credential.key
        )

        r = c.post(f"/credentials/approvals/{signed.pk}/decide/", {"decision": "approve"})
        signed.refresh_from_db()
        assert signed.state == SignedAgreement.State.SIGNED, "refused without one"
        assert (
            "cannot be approved until the applicant has a confirmed"
            in c.get(r["Location"]).content.decode()
        )

        # A personal address is not one, confirmed or not.
        addresses.add(
            member, f"personal{n}@gmail.com", kind="personal", confirmed=True, proof="mailbox"
        )
        c.post(f"/credentials/approvals/{signed.pk}/decide/", {"decision": "approve"})
        signed.refresh_from_db()
        assert signed.state == SignedAgreement.State.SIGNED, "and not any address will do"

        # A confirmed address at the institution's own domain grants it.
        addresses.add(
            member, f"no.badge{n}@example.edu", kind="institution", confirmed=True, proof="mailbox"
        )
        c.post(f"/credentials/approvals/{signed.pk}/decide/", {"decision": "approve"})
        signed.refresh_from_db()
        assert signed.state == SignedAgreement.State.APPROVED


def test_a_downloaded_agreement_is_named_after_who_signed_what_and_when():
    """ "agreement-6-v2.pdf" says nothing in a folder of them."""
    from apps.credentials.services import agreement_pdf_name
    from apps.ops.models import ClubSetting

    call_command("club_import")
    ClubSetting.objects.update_or_create(key="club.short_name", defaults={"value": "Test ARC"})
    st, _it, t_st, _t_it = _setup()
    member = _user("named@example.org", first_name="Gregory", last_name="Nitkowski")
    a = _approved(member, t_st, timezone.now().date())
    member.callsign = "N2BSA"
    member.save(update_fields=["callsign"])
    a.expires_on = dt.date(2027, 9, 1)
    a.save(update_fields=["expires_on"])
    assert agreement_pdf_name(a) == "Nitkowski_Gregory_N2BSA_exp20270901_station_access.pdf"

    # A segment with nothing to say is left out rather than written empty.
    a.expires_on = None
    member.callsign = ""
    member.save(update_fields=["callsign"])
    a.save(update_fields=["expires_on"])
    assert agreement_pdf_name(a) == "Nitkowski_Gregory_station_access.pdf"


def test_an_address_that_is_somebody_elses_is_not_evidence_about_this_member():
    """Approving must not use an address already confirmed to another member.

    Adding it unconfirmed skipped the check that refuses a duplicate, so one person's address
    stood as evidence about another. Typing it at approval is the approver standing behind it,
    which confirms it — and confirming is what refuses an address that is already taken.
    """
    from apps.accounts import addresses
    from apps.ops.models import ClubSetting

    call_command("club_import")
    ClubSetting.objects.update_or_create(
        key="trusted_email_domains", defaults={"value": ["example.edu"]}
    )
    st, _it, t_st, _t_it = _setup()
    advisor = _user("adv6@example.org", "advisor", category="faculty")
    owner = _user("owner@example.org", first_name="Bob", last_name="Owner")
    addresses.add(owner, "shared@example.edu", kind="institution", confirmed=True, proof="officer")
    member = _user("other@example.org", first_name="Some", last_name="Oneelse")
    signed = SignedAgreement.objects.create(
        user=member, template=t_st, credential=st, signer_name="Some Oneelse"
    )

    c = Client()
    c.force_login(advisor)
    # Somebody else's address cannot be confirmed onto this account at all, which is the check
    # that approving used to skip by adding it unconfirmed.
    with pytest.raises(addresses.AddressInUse):
        addresses.add(
            member, "shared@example.edu", kind="institution", confirmed=True, proof="officer"
        )

    r = c.post(f"/credentials/approvals/{signed.pk}/decide/", {"decision": "approve"})
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.SIGNED, "no confirmed address of their own"
    assert (
        "cannot be approved until the applicant has a confirmed"
        in c.get(r["Location"]).content.decode()
    )

    # Their own, confirmed on their page, is what grants it.
    addresses.add(member, "theirs@example.edu", kind="institution", confirmed=True, proof="mailbox")
    c.post(f"/credentials/approvals/{signed.pk}/decide/", {"decision": "approve"})
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.APPROVED


def test_an_approver_clears_the_institution_address_from_the_row_it_blocks():
    """FR-126 on the queue: a member held up by FR-27 is unblocked from the row that says so,
    without a trip to their Edit page."""
    from apps.accounts import addresses

    call_command("club_import")
    ClubSetting.objects.update_or_create(
        key="trusted_email_domains", defaults={"value": ["example.edu"]}
    )
    _, _, t_st, _ = _setup()
    advisor = _user("adv6@example.org", "advisor", category="faculty")
    member = _user("nobadge@example.org", first_name="No", last_name="Badge")
    addresses.add(member, "nobadge@example.org", kind="personal", confirmed=True)
    signed = SignedAgreement.objects.create(
        user=member, template=t_st, credential=t_st.credential, signer_name="No Badge"
    )
    c = Client()
    c.force_login(advisor)
    decide = f"/credentials/approvals/{signed.pk}/decide/"

    # None on the account: the row asks for it, and adding it offers the click.
    body = c.get("/credentials/approvals/").content.decode()
    assert "Confirm it yourself if you know it is theirs" in body
    c.post(decide, {"action": "address_add", "address": "no.badge@example.edu"})
    assert (
        "Confirm no.badge@example.edu myself" in c.get("/credentials/approvals/").content.decode()
    )

    asked = c.post(decide, {"action": "address_confirm", "address": "no.badge@example.edu"})
    c.post(asked["Location"], {"password": "pw-Testing-123"})  # Confirm Access first
    c.post(decide, {"action": "address_confirm", "address": "no.badge@example.edu"})
    row = member.addresses.get(address="no.badge@example.edu")
    assert row.confirmed and row.proof == "officer"
    assert AuditLog.objects.get(action="address.confirmed").after == {
        "address": "no.badge@example.edu",
        "proof": "officer",
    }
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.SIGNED, "confirming is not approving"

    c.post(decide, {"decision": "approve"})
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.APPROVED


def test_an_institution_address_nobody_proved_is_not_enough_to_grant_access():
    """Nobody has stood behind it, so it is not evidence that anybody is in the directory.

    Two ways that happens: an address never confirmed at all, and one confirmed only because
    whoever made the account typed it in.
    """
    from apps.accounts import addresses
    from apps.ops.models import ClubSetting

    call_command("club_import")
    ClubSetting.objects.update_or_create(
        key="trusted_email_domains", defaults={"value": ["example.edu"]}
    )
    st, _it, t_st, _t_it = _setup()
    advisor = _user("adv7@example.org", "advisor", category="faculty")
    member = _user("unconf@example.org", first_name="Un", last_name="Confirmed")
    addresses.add(member, "unconfirmed@example.edu", kind="institution")  # not confirmed
    signed = SignedAgreement.objects.create(
        user=member, template=t_st, credential=st, signer_name="Un Confirmed"
    )
    c = Client()
    c.force_login(advisor)
    assert (
        "cannot be approved until the applicant has a confirmed"
        in c.get("/credentials/approvals/").content.decode()
    )
    c.post(f"/credentials/approvals/{signed.pk}/decide/", {"decision": "approve"})
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.SIGNED


def test_an_address_vouched_for_at_sign_up_does_not_grant_access_until_it_is_proved():
    """Joining by a link that was copied and passed on proves nothing about the mailbox.

    Joining through an invitation sent to an institution address counts as confirming it,
    distinguished by a second token carried only on the emailed link rather than on the one anybody
    can copy and paste.
    """
    from apps.accounts import addresses
    from apps.ops.models import ClubSetting

    call_command("club_import")
    ClubSetting.objects.update_or_create(
        key="trusted_email_domains", defaults={"value": ["example.edu"]}
    )
    st, _it, t_st, _t_it = _setup()
    advisor = _user("adv8@example.org", "advisor", category="faculty")
    member = _user("vouched@example.org", first_name="Vou", last_name="Ched")
    addresses.add(
        member, "vouched@example.edu", kind="institution", confirmed=True, proof="vouched"
    )
    signed = SignedAgreement.objects.create(
        user=member, template=t_st, credential=st, signer_name="Vou Ched"
    )
    c = Client()
    c.force_login(advisor)
    c.post(f"/credentials/approvals/{signed.pk}/decide/", {"decision": "approve"})
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.SIGNED, "vouched for is not proved"

    # It signs them in all the same: nothing waits on mail arriving (FR-103).
    assert "vouched@example.edu" in addresses.confirmed(member)

    # An officer standing behind it raises the standing without unconfirming it first.
    addresses.mark_confirmed(member, "vouched@example.edu", advisor)
    assert member.addresses.get(address="vouched@example.edu").proof == "officer"
    c.post(f"/credentials/approvals/{signed.pk}/decide/", {"decision": "approve"})
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.APPROVED


def test_signing_twice_makes_one_signature_one_queue_card_and_one_message():
    """A double-click on Sign it is one act, not two.

    Signing the agreements for a member once sent two notifications for one agreement.
    Nothing guarded the POST, so the second
    submission made a second row awaiting approval, rendered a second PDF, and told every
    approver again. The member could not see it: their own page keeps the latest signature per
    agreement, so the duplicate showed only in the approver's queue and in their messages.
    """
    call_command("club_import")
    st, it, t_st, t_it = _setup()
    advisor = _user("adv-dup@example.org", "advisor", category="faculty")
    member = _user("mem-dup@example.org", first_name="Mem", last_name="Ber")
    Outbox.objects.all().delete()

    c = Client()
    c.force_login(member)
    form = {"signer_name": member.full_name, "affirm": "on"}
    c.post(f"/credentials/agreements/{t_st.pk}/sign/", form)
    c.post(f"/credentials/agreements/{t_st.pk}/sign/", form)  # the second click

    pending = SignedAgreement.objects.filter(
        user=member, template=t_st, state=SignedAgreement.State.SIGNED
    )
    assert pending.count() == 1
    assert (
        Outbox.objects.filter(user=advisor, category="agreement").count() == 1
    )  # told once, not twice

    # And the approver sees one card, with one Approve on it.
    a = c.post(f"/credentials/agreements/{t_st.pk}/sign/", form, follow=True).content.decode()
    assert "already signed" in a  # the member is told where it stands, not that it failed
    c.force_login(advisor)
    assert c.get("/credentials/approvals/").content.decode().count("decide-row") == 1

    # The other agreement is its own signature: the guard is per agreement, not per member.
    c.force_login(member)
    c.post(f"/credentials/agreements/{t_it.pk}/sign/", form)
    assert SignedAgreement.objects.filter(user=member, state="signed").count() == 2


def test_a_signature_records_the_address_nginx_passes_on():
    """FR-22: behind nginx on a unix socket REMOTE_ADDR is empty and the
    visitor's address arrives in X-Real-IP, so a signature on production recorded none."""
    call_command("club_import")
    _, _, t_st, _ = _setup()
    member = _user("mem-ip@example.org", first_name="Mem", last_name="Ip")
    c = Client(REMOTE_ADDR="")
    c.force_login(member)
    form = {"signer_name": member.full_name, "affirm": "on"}
    c.post(f"/credentials/agreements/{t_st.pk}/sign/", form, HTTP_X_REAL_IP="203.0.113.5")
    assert SignedAgreement.objects.get(user=member, template=t_st).signer_ip == "203.0.113.5"


def test_a_declined_agreement_can_be_signed_again():
    """The guard holds only what is waiting. A decline sends the member back to the form,
    and signing again there must make a new signature."""
    call_command("club_import")
    st, it, t_st, t_it = _setup()
    member = _user("mem-resign@example.org", first_name="Mem", last_name="Ber")
    SignedAgreement.objects.create(
        user=member,
        template=t_st,
        credential=st,
        signer_name=member.full_name,
        state=SignedAgreement.State.DECLINED,
    )

    c = Client()
    c.force_login(member)
    c.post(
        f"/credentials/agreements/{t_st.pk}/sign/",
        {"signer_name": member.full_name, "affirm": "on"},
    )
    assert SignedAgreement.objects.filter(user=member, template=t_st).count() == 2
    assert (
        SignedAgreement.objects.filter(
            user=member, template=t_st, state=SignedAgreement.State.SIGNED
        ).count()
        == 1
    )


def test_an_agreement_cannot_be_signed_until_the_institution_address_is_proved():
    """The address is asked for before the signature, not after it (FR-27).

    The applicant confirms their institution account before they can sign any agreement.
    Asking only at approval let somebody sign, wait, and then be
    told of a thing they could have fixed at the start; and it left the approver a queue of
    signatures none of which could be acted on.
    """
    from apps.accounts import addresses
    from apps.ops.models import ClubSetting

    call_command("club_import")
    ClubSetting.objects.update_or_create(
        key="trusted_email_domains", defaults={"value": ["example.edu"]}
    )
    st, it, t_st, t_it = _setup()
    member = _user("unproved@example.org", first_name="Un", last_name="Proved")
    addresses.add(member, "unproved@example.org", kind="personal", confirmed=True)

    c = Client()
    c.force_login(member)
    page = c.get("/credentials/agreements/").content.decode()
    assert "cannot be signed until your example.edu address is proved" in page
    assert "Sign it" not in page  # the form is not offered at all

    form = {"signer_name": member.full_name, "affirm": "on"}
    c.post(f"/credentials/agreements/{t_st.pk}/sign/", form)
    assert not SignedAgreement.objects.filter(user=member).exists()

    # An address at the institution's domain that nobody proved is not enough either: it is the
    # proof that is being asked for, not the spelling (§2.6).
    addresses.add(
        member, "un.proved@example.edu", kind="institution", confirmed=True, proof="vouched"
    )
    c.post(f"/credentials/agreements/{t_st.pk}/sign/", form)
    assert not SignedAgreement.objects.filter(user=member).exists()

    # Proved, and the form is there and works. A fresh session, so the refusals above are not
    # still queued as flash messages on the page being read.
    member.addresses.filter(kind="institution").update(proof="officer")
    c = Client()
    c.force_login(member)
    page = c.get("/credentials/agreements/").content.decode()
    assert "cannot be signed until" not in page and "Sign it" in page
    c.post(f"/credentials/agreements/{t_st.pk}/sign/", form)
    assert SignedAgreement.objects.filter(
        user=member, template=t_st, state=SignedAgreement.State.SIGNED
    ).exists()


def test_the_home_banner_counts_the_approvals_and_the_messages_and_lists_neither():
    """The banner summarizes; it does not recite.

    A banner reading "5 unread notices:" followed by every subject, with three in the approvals
    queue and eight unread in Messages, gave the wrong number: it counted the five it had room
    to show. The numbers it carries are the ones on the two sidebar badges.
    """
    from apps.comms.services import compose

    call_command("club_import")
    st, it, t_st, t_it = _setup()
    advisor = _user("adv-banner@example.org", "advisor", category="faculty")
    member = _user("mem-banner@example.org", first_name="Mem", last_name="Ber")
    for template in (t_st, t_it):
        SignedAgreement.objects.create(
            user=member,
            template=template,
            credential=template.credential,
            signer_name="Mem Ber",
            state=SignedAgreement.State.SIGNED,
        )
    for n in range(6):
        compose(advisor, "agreement", f"Agreement to review: number {n}", "<p>x</p>")

    c = Client()
    c.force_login(advisor)
    home = c.get("/").content.decode()
    banner = home.split("My next slots")[0]
    assert "2 agreements waiting for your approval" in banner  # what the queue actually holds
    assert "6 unread messages" in banner  # what the Messages badge says
    assert "number 0" not in banner and "number 5" not in banner  # and not one subject


def test_an_archived_members_signatures_leave_the_queue_and_come_back_with_them():
    """Nobody is left holding a card they can neither approve nor clear.

    Found on the live site after a deploy: two agreements sat awaiting approval for
    an account that had since been archived. It could not sign in, held no groups and had no
    address, so the FR-27 check refused approval and nothing else would clear it either.

    The signature is kept rather than withdrawn. Archiving is reversible, and `restore_member`
    promises that nothing was lost while the record was away, so the queue is filtered and the
    record is left alone.
    """
    from apps.accounts.services import archive_member, restore_member, set_access

    call_command("club_import")
    st, it, t_st, t_it = _setup()
    advisor = _user("adv-arch@example.org", "advisor", category="faculty")
    member = _user("mem-arch@example.org", first_name="Arch", last_name="Ived")
    signed = SignedAgreement.objects.create(
        user=member,
        template=t_st,
        credential=st,
        signer_name="Arch Ived",
        state=SignedAgreement.State.SIGNED,
    )

    c = Client()
    c.force_login(advisor)
    assert "1 waiting for approval" in c.get("/credentials/approvals/").content.decode()

    archive_member(advisor, member, reason="left the club")
    page = c.get("/credentials/approvals/").content.decode()
    assert "Arch Ived" not in page
    assert "1 waiting for approval" not in page  # the badge and the queue agree

    # The record is untouched, and approving it from a held URL is refused rather than granting
    # access to nobody.
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.SIGNED
    r = c.post(f"/credentials/approvals/{signed.pk}/decide/", {"decision": "approve"})
    signed.refresh_from_db()
    assert signed.state == SignedAgreement.State.SIGNED
    assert "account is archived" in c.get(r["Location"]).content.decode()

    # And it comes back with the member -- but only once they have access again, because
    # `restore_member` deliberately leaves the status alone: "an account comes out of the
    # archive exactly as it went in, Closed or Suspended, and somebody gives it access back as
    # a separate, deliberate act."
    restore_member(advisor, member)
    assert "Arch Ived" not in c.get("/credentials/approvals/").content.decode()
    set_access(advisor, member, ["member"], "back from the archive")
    assert "Arch Ived" in c.get("/credentials/approvals/").content.decode()


def test_every_way_of_ending_an_account_takes_its_signatures_out_of_the_queue():
    """Four mechanisms, not one: closing, suspending, archiving and deleting; only deleting
    cannot be reversed.

    Closing and suspending leave `is_active` alone and empty the groups instead, so a filter on
    `is_active` catches archiving and deletion and misses half of them. The test is the one the
    accounts manager documents: an account that can be used is in a group and can sign in.
    """
    from apps.accounts.services import archive_member, close_account, delete_account, suspend

    call_command("club_import")
    st, it, t_st, t_it = _setup()
    advisor = _user("adv-ends@example.org", "advisor", category="faculty")
    sysadmin = _user("root-ends@example.org", "sysadmin")  # only a sysadmin deletes
    c = Client()
    c.force_login(advisor)

    endings = {
        "closed": lambda actor, u: close_account(actor, u, "left the club"),
        "suspended": lambda actor, u: suspend(actor, u, "conduct"),
        "archived": lambda actor, u: archive_member(actor, u, "graduated"),
        "deleted": lambda actor, u: delete_account(sysadmin, u, "asked to be removed"),
    }
    for n, (how, end) in enumerate(endings.items()):
        member = _user(f"ends{n}@example.org", first_name="Ends", last_name=f"Way{n}")
        signed = SignedAgreement.objects.create(
            user=member,
            template=t_st,
            credential=st,
            signer_name=member.full_name,
            state=SignedAgreement.State.SIGNED,
        )
        assert f"Ends Way{n}" in c.get("/credentials/approvals/").content.decode(), how

        end(advisor, member)
        page = c.get("/credentials/approvals/").content.decode()
        assert f"Ends Way{n}" not in page, how
        assert "waiting for approval" not in page, f"{how}: the badge must agree with the queue"

        # The signature stays on the record, and approving it from a held URL is refused.
        signed.refresh_from_db()
        assert signed.state == SignedAgreement.State.SIGNED, how
        r = c.post(f"/credentials/approvals/{signed.pk}/decide/", {"decision": "approve"})
        signed.refresh_from_db()
        assert signed.state == SignedAgreement.State.SIGNED, how
        said = c.get(r["Location"]).content.decode()
        assert "nobody" in said, how
        # Deletion is the one that cannot be undone, so it is the one that promises nothing.
        if how == "deleted":
            assert "comes back with them" not in said
        else:
            assert "comes back with them" in said, how


def test_a_paragraph_alone_in_a_list_item_is_unwrapped_for_the_pdf():
    """PDF/UA-1 7.2-20: a list item holds only a label and a body, and WeasyPrint tags a <p>
    inside an <li> as a third child. Agreement text that wraps every item in a paragraph had every
    signed PDF failed by veraPDF. Only the PDF's markup changes; the
    stored text and its hash do not."""
    from apps.credentials.services import pdf_list_items

    assert pdf_list_items('<ul><li><p class="x">One</p></li>\n<li> <p>Two</p> </li></ul>') == (
        "<ul><li>One</li>\n<li>Two</li></ul>"
    )
    two = "<ul><li><p>a</p><p>b</p></li></ul>"
    assert pdf_list_items(two) == two, "several paragraphs are left as they are"


def test_one_source_says_which_domain_is_the_institutions():
    """An address's kind followed the student category's domain while the agreement rule read the
    trusted domains, so a club whose two settings differed could never prove an institution
    address. The trusted domains are the one source, the category the fallback."""
    from apps.accounts.addresses import kind_for
    from apps.accounts.models import Address
    from apps.credentials.views import institution_address_ok
    from apps.ops.config import institution_email_domain
    from apps.ops.models import ClubSetting

    ClubSetting.objects.update_or_create(
        key="trusted_email_domains", defaults={"value": ["example.org", "staff.example.org"]}
    )
    ClubSetting.objects.update_or_create(
        key="member_categories",
        defaults={"value": [{"key": "student", "label": "Student", "email_domain": "uni.example"}]},
    )
    assert kind_for("ada@example.org") == Address.Kind.INSTITUTION
    assert kind_for("bo@staff.example.org") == Address.Kind.INSTITUTION
    assert institution_address_ok("ada@example.org")
    assert kind_for("cy@uni.example") == Address.Kind.PERSONAL, "the trusted list wins"
    assert institution_email_domain() == "example.org", "the field's label agrees with the rule"
    # with no trusted list, the category's domain is the fallback, for both
    ClubSetting.objects.filter(key="trusted_email_domains").update(value=[])
    assert kind_for("cy@uni.example") == Address.Kind.INSTITUTION
    assert institution_address_ok("cy@uni.example") and institution_email_domain() == "uni.example"


def test_the_rotation_summary_reaches_the_advisor_who_rotated_and_each_sysadmin_once(settings):
    from cryptography.fernet import Fernet

    from apps.credentials.services import rotate_shared_secret

    settings.FIELD_ENCRYPTION_KEY = Fernet.generate_key().decode()
    _setup()
    advisor = _user("adv@example.org", "advisor", first_name="Ada", last_name="Visor")
    sys1 = _user("s1@example.org", "sysadmin", first_name="Sy", last_name="One")
    sys2 = _user("s2@example.org", "sysadmin", first_name="Sy", last_name="Two")
    member = _user("m@example.org", first_name="Mo", last_name="M")
    rotate_shared_secret(advisor, "c0rrect-horse", timezone.now().date())
    summaries = Outbox.objects.filter(category="security", subject__contains="former holder")
    assert sorted(o.user_id for o in summaries) == sorted([advisor.pk, sys1.pk, sys2.pk])
    rotate_shared_secret(sys1, "battery-staple", timezone.now().date())
    assert summaries.filter(user=sys1).count() == 2  # once per rotation, though sys1 rotated
    assert not Outbox.objects.filter(user=member, subject__contains="former holder").exists()


def _pdf_objects(pdf: bytes) -> bytes:
    """The PDF's own bytes with every compressed stream inflated, so its objects can be read."""
    import re
    import zlib

    # The data runs to the newline before "endstream", a carriage return of its own included: a
    # compressed stream can end on that byte, and cutting it off broke one PDF in a few hundred.
    # decompressobj stops at the stream's own end and leaves anything after it alone.
    out = [pdf]
    for m in re.finditer(rb"stream\r?\n(.*?)\nendstream", pdf, re.S):
        try:
            out.append(zlib.decompressobj().decompress(m.group(1)))
        except zlib.error:
            pass
    return b"\n".join(out)


def test_the_signed_pdf_is_tagged_for_a_screen_reader(settings, tmp_path):
    """A signed agreement is read by people who use a screen reader too (FR-22): the PDF carries
    its structure tree, its language, its title and the PDF/UA identifier."""
    from apps.credentials.services import render_agreement_pdf

    settings.MEDIA_ROOT = tmp_path
    st, it, t_st, t_it = _setup()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    c = Client()
    c.force_login(mem)
    c.post(f"/credentials/agreements/{t_st.pk}/sign/", {"affirm": "on", "signer_name": "Mo Member"})
    objects = _pdf_objects(render_agreement_pdf(SignedAgreement.objects.get(user=mem)))
    for marker in (b"/StructTreeRoot", b"/MarkInfo", b"/Lang", b"/Title", b"pdfuaid:part"):
        assert marker in objects, marker


def test_the_pdf_reader_keeps_a_stream_that_ends_in_a_carriage_return():
    """A compressed stream may end on that byte; the reader above once cut it off and skipped it."""
    import zlib

    data = next(
        d
        for n in range(100000)
        if (d := zlib.compress(f"<</StructTreeRoot 3 0 R>> {n}".encode())).endswith(b"\r")
    )
    pdf = b"1 0 obj\n<</Length %d>>\nstream\n" % len(data) + data + b"\nendstream\nendobj\n"
    assert b"/StructTreeRoot" in _pdf_objects(pdf)


def test_the_re_sign_queue_is_approved_in_bulk_after_a_confirmation_naming_the_count():
    """FR-28: tick signatures, see them listed with their expiry and the count, then approve;
    each is its own decision (FR-128), and one FR-27 blocks is left out and named."""
    from apps.accounts import addresses
    from apps.credentials.models import CredentialDecision
    from apps.ops.models import ClubSetting

    call_command("club_import")
    ClubSetting.objects.update_or_create(
        key="trusted_email_domains", defaults={"value": ["example.edu"]}
    )
    st, it, t_st, t_it = _setup()
    advisor = _user("adv6@example.org", "advisor", category="faculty")
    signed = []
    for n in range(3):
        m = _user(f"m{n}@example.org", first_name="Mem", last_name=f"Ber{n}")
        if n < 2:  # the third has no institution address, so FR-27 holds it back
            addresses.add(
                m, f"m{n}@example.edu", kind="institution", confirmed=True, proof="mailbox"
            )
        signed.append(
            SignedAgreement.objects.create(
                user=m, template=t_st, credential=st, signer_name=f"Mem Ber{n}"
            )
        )
    c = Client()
    c.force_login(advisor)
    page = c.get("/credentials/approvals/").content.decode()
    assert "Select every signature" in page
    assert page.count('name="pick"') == 2  # no box on the row FR-27 blocks

    picks = {"pick": [a.pk for a in signed]}  # a forged tick on the blocked one as well
    r = c.post("/credentials/approvals/approve/", picks)
    body = r.content.decode()
    assert "Approve 2 signatures?" in body and "Mem Ber2" in body and "left out" in body
    assert not SignedAgreement.objects.filter(state=SignedAgreement.State.APPROVED).exists()

    r = c.post("/credentials/approvals/approve/", {**picks, "confirm": "yes"})
    assert r.status_code == 302
    states = [SignedAgreement.objects.get(pk=a.pk).state for a in signed]
    assert states == ["approved", "approved", "signed"]
    assert CredentialDecision.objects.filter(action=CredentialDecision.Action.APPROVED).count() == 2
    after = c.get(r["Location"]).content.decode()
    assert "Approved 2 signatures." in after and "Mem Ber2" in after

    assert c.post("/credentials/approvals/approve/", {}).status_code == 302  # nothing ticked
    outsider = _user("plain@example.org")
    c.force_login(outsider)
    assert c.post("/credentials/approvals/approve/", picks).status_code == 404


def test_the_member_roster_csv_reads_groups_in_one_query_however_many_members(
    django_assert_max_num_queries,
):
    _setup()
    off = _user("off@example.org", "officer", first_name="An", last_name="Officer")
    for i in range(12):
        _user(f"m{i}@example.org", first_name=f"Mem{i}", last_name="Ber")
    c = Client()
    c.force_login(off)
    with django_assert_max_num_queries(15):
        assert c.get("/members/roster/?format=csv").status_code == 200


def test_the_computer_password_page_says_so_when_the_key_has_changed(settings):
    """After the field key was rotated, the stored password no longer opens: the page said 500."""
    from cryptography.fernet import Fernet

    settings.FIELD_ENCRYPTION_KEY = Fernet.generate_key().decode()
    _, _, _, t_it = _setup()
    holder = _user("h@example.org", first_name="Ho", last_name="Lder")
    _approved(holder, t_it, timezone.now().date() + dt.timedelta(days=200))
    from apps.credentials.services import set_shared_secret

    set_shared_secret(holder, "c0rrect-horse", timezone.now().date())
    settings.FIELD_ENCRYPTION_KEY = Fernet.generate_key().decode()
    c = Client()
    c.force_login(holder)
    r = _confirmed(c).get("/credentials/computer-password/")
    assert r.status_code == 200
    assert b"c0rrect-horse" not in r.content
    assert b"saved under an earlier encryption key" in r.content


def test_the_seal_is_an_uploaded_logo_wherever_the_server_runs(settings, tmp_path, monkeypatch):
    """An uploaded logo lives under MEDIA_ROOT; the watermark finds it there, not by a path
    relative to the directory the server happens to start in."""
    from apps.credentials.services import _seal_data_uri

    settings.MEDIA_ROOT = tmp_path / "media"
    (tmp_path / "media" / "branding").mkdir(parents=True)
    (tmp_path / "media" / "branding" / "logo.png").write_bytes(b"png bytes")
    ClubSetting.objects.update_or_create(
        key="branding.logo", defaults={"value": "media/branding/logo.png"}
    )
    (tmp_path / "elsewhere").mkdir()
    monkeypatch.chdir(tmp_path / "elsewhere")
    assert _seal_data_uri() == "data:image/png;base64,cG5nIGJ5dGVz"


def test_a_confirmation_for_the_computer_password_does_not_raise_the_level():
    """Each guarded act keeps its own ask: confirming for the computer password, and leaving
    without reading it, leaves nothing that raises a sysadmin's level."""
    _, _, _, t_it = _setup()
    holder = _user("sysh@example.org", first_name="Sy", last_name="Sholder")
    holder.is_superuser = True
    holder.save()
    _approved(holder, t_it, timezone.now().date() + dt.timedelta(days=200))
    c = Client()
    c.force_login(holder)
    c.get("/")
    r = c.get("/credentials/computer-password/")
    assert "/accounts/reauthenticate/" in r["Location"]
    c.post("/accounts/reauthenticate/", {"password": "pw-Testing-123"})
    r = c.post("/me/level/", {"view": "sysadmin"})
    assert "/accounts/reauthenticate/" in r["Location"]
    assert c.session["acting_view"] != "sysadmin"


def test_rotating_the_password_queues_each_holders_message_rather_than_sending_it(settings):
    """FR-34, technical A33: a request that writes to many people leaves delivery to the
    outbox:send job, so a club with dozens of holders does not run the request past its limit."""
    from cryptography.fernet import Fernet

    settings.FIELD_ENCRYPTION_KEY = Fernet.generate_key().decode()
    _, _, _, t_it = _setup()
    sysadmin = _user("rq@example.org", "sysadmin", first_name="Sys", last_name="Admin")
    holders = [_user(f"rq{i}@example.org", first_name="Ho", last_name=f"L{i}") for i in range(3)]
    today = timezone.now().date()
    for h in holders:
        _approved(h, t_it, today + dt.timedelta(days=200))
    c = Client()
    c.force_login(sysadmin)
    session = c.session
    session["acting_view"] = "sysadmin"
    session.save()
    c.post(
        "/credentials/computer-password/manage/",
        {"password": "c0rrect-horse", "password2": "c0rrect-horse", "effective_date": today},
    )
    told = Outbox.objects.filter(user__in=holders, subject__contains="password has changed")
    assert told.count() == 3
    assert set(told.values_list("state", flat=True)) == {Outbox.State.QUEUED}


def test_an_approver_adding_an_address_to_their_own_account_is_sent_to_confirm_access():
    call_command("club_import")
    _, _, t_st, _ = _setup()
    advisor = _user("adv7@example.org", "advisor", category="faculty")
    signed = SignedAgreement.objects.create(
        user=advisor, template=t_st, credential=t_st.credential, signer_name="Ad Visor"
    )
    c = Client()
    c.force_login(advisor)
    r = c.post(
        f"/credentials/approvals/{signed.pk}/decide/",
        {"action": "address_add", "address": "mine@example.edu"},
    )
    assert r.status_code == 302 and "/accounts/reauthenticate/" in r["Location"]


def test_after_confirm_access_an_approver_is_back_on_the_approvals_page():
    call_command("club_import")
    _, _, t_st, _ = _setup()
    advisor = _user("adv8@example.org", "advisor", category="faculty")
    signed = SignedAgreement.objects.create(
        user=advisor, template=t_st, credential=t_st.credential, signer_name="Ad Visor"
    )
    c = Client()
    c.force_login(advisor)
    r = c.post(
        f"/credentials/approvals/{signed.pk}/decide/",
        {"action": "address_add", "address": "mine@example.edu"},
    )
    r = c.post(r["Location"], {"password": "pw-Testing-123"})
    assert r["Location"] == "/credentials/approvals/"
    assert c.get(r["Location"]).status_code == 200
