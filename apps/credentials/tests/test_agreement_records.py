"""Signed agreements as records: a renewal ends the approval it replaces (FR-28, FR-128), the
expiry notice survives a missed night (FR-28), the PDF renders only what the page carries, in
UTC, and keeps who signed (FR-23), rotation reads holders in one query (FR-34), and contact
details in the reports follow the contact permission (FR-87)."""

import base64
import datetime as dt
import importlib
import urllib.request
import zoneinfo

import pytest
from django.contrib.auth.models import Group, Permission
from django.db import connection
from django.template.loader import render_to_string
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from apps.accounts.models import User
from apps.comms.models import Outbox
from apps.credentials.models import (
    AgreementTemplate,
    CredentialDecision,
    CredentialType,
    SignedAgreement,
)
from apps.credentials.services import agreement_expiry_run, approve
from apps.ops.models import AuditLog, ClubSetting

pytestmark = pytest.mark.django_db


def _user(email, level="member", **kw):
    u = User.objects.create_user(email, "pw-Testing-123", **kw)
    if level == "sysadmin":
        u.is_superuser = True
    else:
        u.groups.set(Group.objects.filter(name=level))
    u.category = "student"
    u.save()
    return u


def _template(key="sa", credential_key="station_access", title="Station Agreement"):
    ct, _ = CredentialType.objects.get_or_create(
        key=credential_key, defaults={"label": "Station access", "established_by": "agreement"}
    )
    return AgreementTemplate.objects.create(
        key=key,
        credential=ct,
        title=title,
        audience=["student"],
        version=1,
        content_hash="h1",
        html="<p>Rules.</p>",
        effective_date="2026-01-01",
        is_current=True,
    )


def _signed(user, template, **kw):
    return SignedAgreement.objects.create(
        user=user,
        template=template,
        credential=template.credential,
        signer_name=user.full_name,
        content_hash=template.content_hash,
        **kw,
    )


def _approved(user, template, expires, **kw):
    kw.setdefault("approved_at", timezone.now())
    return _signed(user, template, state="approved", expires_on=expires, **kw)


# ------------------------------------------------------------------------- renewal ---


def test_approving_a_renewal_ends_the_old_approval_and_its_expiry_sends_no_mail():
    t = _template()
    adv = _user("adv@example.org", "advisor", first_name="Ada", last_name="Visor")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    today = timezone.now().date()
    old = _approved(mem, t, today + dt.timedelta(days=20))
    new = _signed(mem, t)

    approve(adv, new)

    old.refresh_from_db()
    assert old.state != SignedAgreement.State.APPROVED
    assert old.decisions.filter(action=CredentialDecision.Action.SUPERSEDED).exists()
    assert AuditLog.objects.filter(action="agreement.superseded").exists()
    # Neither the 30-day notice tonight nor the expiry notice on the old date reaches someone
    # who holds a valid approval.
    assert agreement_expiry_run()["notices_30"] == 0
    later = agreement_expiry_run(timezone.now() + dt.timedelta(days=21))
    assert later["notices_expiry"] == 0
    assert not Outbox.objects.filter(user=mem, subject__contains="expired").exists()


def test_approving_one_credential_leaves_another_credentials_approval_alone():
    station = _template()
    computer = _template("it", "it_access", "Computer Agreement")
    adv = _user("adv@example.org", "advisor", first_name="Ada", last_name="Visor")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    other = _approved(mem, computer, timezone.now().date() + dt.timedelta(days=20))
    approve(adv, _signed(mem, station))
    other.refresh_from_db()
    assert other.state == SignedAgreement.State.APPROVED


def test_approving_an_older_signature_leaves_a_newer_approval_standing():
    t = _template()
    adv = _user("adv@example.org", "advisor", first_name="Ada", last_name="Visor")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    older = _signed(mem, t, state="declined")
    newer = _approved(mem, t, timezone.now().date() + dt.timedelta(days=300))
    SignedAgreement.objects.filter(pk=older.pk).update(
        signed_at=newer.signed_at - dt.timedelta(days=1)
    )
    older.refresh_from_db()

    approve(adv, older)  # the decline reversed

    newer.refresh_from_db()
    assert newer.state == SignedAgreement.State.APPROVED


def test_a_replaced_approval_ends_today_not_on_its_old_date():
    t = _template()
    adv = _user("adv@example.org", "advisor", first_name="Ada", last_name="Visor")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    today = timezone.now().date()
    old = _approved(mem, t, today + dt.timedelta(days=20))
    approve(adv, _signed(mem, t))
    old.refresh_from_db()
    assert old.expires_on == today


def test_approving_one_agreement_leaves_another_agreement_for_the_same_access_alone():
    station = _template()
    rules = _template("sr", title="Station Rules")  # a second agreement granting station access
    adv = _user("adv@example.org", "advisor", first_name="Ada", last_name="Visor")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    other = _approved(mem, rules, timezone.now().date() + dt.timedelta(days=20))
    approve(adv, _signed(mem, station))
    other.refresh_from_db()
    assert other.state == SignedAgreement.State.APPROVED


def test_approving_a_new_version_ends_the_approval_of_the_old_one():
    v1 = _template()
    v2 = AgreementTemplate.objects.create(
        key="sa",
        credential=v1.credential,
        title="Station Agreement",
        audience=["student"],
        version=2,
        content_hash="h2",
        html="<p>New rules.</p>",
        effective_date="2026-06-01",
        is_current=True,
    )
    AgreementTemplate.objects.filter(pk=v1.pk).update(is_current=False)
    adv = _user("adv@example.org", "advisor", first_name="Ada", last_name="Visor")
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    old = _approved(mem, v1, timezone.now().date() + dt.timedelta(days=20))
    approve(adv, _signed(mem, v2))
    old.refresh_from_db()
    assert old.state == SignedAgreement.State.EXPIRED


# ------------------------------------------------------------ the expired notice ---


def test_an_expiry_missed_by_a_failed_night_is_still_told_once():
    t = _template()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    _approved(mem, t, timezone.now().date() - dt.timedelta(days=3))
    assert agreement_expiry_run()["notices_expiry"] == 1
    assert agreement_expiry_run()["notices_expiry"] == 0, "and only once"


def test_no_expiry_notice_for_someone_who_renewed_before_the_late_run():
    t = _template()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    today = timezone.now().date()
    _signed(mem, t, state="expired", expires_on=today - dt.timedelta(days=3))
    _approved(mem, t, today + dt.timedelta(days=300))
    assert agreement_expiry_run()["notices_expiry"] == 0


# ------------------------------------------------------------------------ the PDF ---


def test_an_agreement_title_cannot_make_the_pdf_fetch_a_url(settings, tmp_path, monkeypatch):
    from apps.credentials.services import render_agreement_pdf

    settings.MEDIA_ROOT = tmp_path
    # The newline ends the CSS string; the braces close the page rule and open one of its own.
    hostile = "Station\n;} } body { background-image: url(http://example.org/leak.png) } x {"
    t = _template(title=hostile)
    ClubSetting.objects.update_or_create(key="club.short_name", defaults={"value": hostile})
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    a = _signed(mem, t)

    fetched = []
    real_open = urllib.request.OpenerDirector.open

    def spy(self, req, *args, **kwargs):
        url = getattr(req, "full_url", req)
        if not str(url).startswith("data:"):
            fetched.append(url)
            raise OSError("no network in tests")
        return real_open(self, req, *args, **kwargs)

    monkeypatch.setattr(urllib.request.OpenerDirector, "open", spy)
    assert render_agreement_pdf(a).startswith(b"%PDF")
    assert fetched == []


def test_text_placed_in_a_css_string_carries_no_line_break():
    from apps.credentials.services import _css_text

    assert _css_text("Station\nAgreement\r\x0c\x00") == "Station Agreement   "
    assert _css_text("Plain title") == "Plain title"


def test_the_pdf_dates_are_utc_whoever_opens_it(settings, tmp_path, monkeypatch):
    """A record does not change with the zone of whoever first asked for it."""
    import django.template.loader

    from apps.credentials.services import render_agreement_pdf

    settings.MEDIA_ROOT = tmp_path
    t = _template()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member")
    a = _approved(
        mem,
        t,
        dt.date(2027, 9, 1),
        approved_at=dt.datetime(2026, 12, 3, 1, 30, tzinfo=dt.UTC),
    )
    rendered = []
    real = django.template.loader.render_to_string

    def keep(*args, **kwargs):
        rendered.append(real(*args, **kwargs))
        return rendered[-1]

    monkeypatch.setattr(django.template.loader, "render_to_string", keep)
    with timezone.override(zoneinfo.ZoneInfo("America/New_York")):
        render_agreement_pdf(a)
    assert "on 3 Dec 2026" in rendered[0] and "2 Dec 2026" not in rendered[0]


def test_a_new_club_logo_reaches_the_next_watermark(settings, tmp_path):
    from apps.credentials.services import watermark_background

    settings.MEDIA_ROOT = tmp_path
    (tmp_path / "branding").mkdir()
    for name, body in (("one.png", b"first logo"), ("two.png", b"second logo")):
        (tmp_path / "branding" / name).write_bytes(body)

    def drawn(css):
        return base64.b64decode(css.removeprefix("url(data:image/svg+xml;base64,").rstrip(")"))

    ClubSetting.objects.update_or_create(
        key="branding.logo", defaults={"value": "media/branding/one.png"}
    )
    first = drawn(watermark_background("APPROVED", "1b6e3a"))
    ClubSetting.objects.update_or_create(
        key="branding.logo", defaults={"value": "media/branding/two.png"}
    )
    second = drawn(watermark_background("APPROVED", "1b6e3a"))
    assert base64.b64encode(b"first logo") in first
    assert base64.b64encode(b"second logo") in second


def _pdf_html(a):
    return render_to_string(
        "credentials/agreement_pdf.html",
        {"a": a, "template": a.template, "decisions": [], "built_at": timezone.now()},
    )


def test_the_signed_record_keeps_the_callsign_and_address_it_was_signed_with():
    t = _template()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member", callsign="N0MEM")
    a = _signed(mem, t)
    mem.callsign = "N0NEW"
    mem.save()
    mem.addresses.update(address="changed@example.org")
    a = SignedAgreement.objects.get(pk=a.pk)
    html = _pdf_html(a)
    assert "(N0MEM)" in html and "account mem@example.org" in html
    assert "N0NEW" not in html and "changed@example.org" not in html


def test_a_record_saved_without_the_signer_still_names_the_account():
    """A row written by the release before during a deploy carries no stored signer."""
    t = _template()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member", callsign="N0MEM")
    a = _signed(mem, t)
    SignedAgreement.objects.filter(pk=a.pk).update(signer_callsign="", signer_email="")
    html = _pdf_html(SignedAgreement.objects.get(pk=a.pk))
    assert "(N0MEM)" in html and "account mem@example.org" in html


def test_a_pdf_stored_by_an_older_rendering_is_rebuilt_when_downloaded(settings, tmp_path):
    from apps.credentials.services import store_agreement_pdf

    settings.MEDIA_ROOT = tmp_path
    t = _template()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member", callsign="N0MEM")
    a = _signed(mem, t)
    store_agreement_pdf(a)
    built = timezone.now() - dt.timedelta(days=1)
    SignedAgreement.objects.filter(pk=a.pk).update(pdf_render_version=1, pdf_built_at=built)
    c = Client()
    c.force_login(mem)
    assert c.get(f"/credentials/agreements/{a.pk}/pdf/").status_code == 200
    a.refresh_from_db()
    assert a.pdf_built_at > built


def test_existing_signatures_are_filled_from_the_account_by_the_migration():
    from django.apps import apps as django_apps

    migration = importlib.import_module(
        "apps.credentials.migrations.0016_the_signer_as_they_signed"
    )
    t = _template()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member", callsign="N0MEM")
    a = _signed(mem, t)
    SignedAgreement.objects.filter(pk=a.pk).update(signer_callsign="", signer_email="")
    migration.fill_from_the_account(django_apps, None)
    a.refresh_from_db()
    assert (a.signer_callsign, a.signer_email) == ("N0MEM", "mem@example.org")


# ---------------------------------------------------------------- password rotation ---


def test_rotation_reads_who_holds_access_in_one_query_however_many_members(settings):
    from cryptography.fernet import Fernet

    from apps.credentials.services import rotate_shared_secret

    settings.FIELD_ENCRYPTION_KEY = Fernet.generate_key().decode()
    t = _template("it", "it_access", "Computer Agreement")
    adv = _user("adv@example.org", "advisor", first_name="Ada", last_name="Visor")
    for i in range(6):
        m = _user(f"m{i}@example.org", first_name=f"Mem{i}", last_name="Ber")
        _approved(m, t, timezone.now().date() + dt.timedelta(days=100))
        AuditLog.objects.create(actor=m, actor_label=str(m), action="shared_secret.viewed")
    with CaptureQueriesContext(connection) as ctx:
        result = rotate_shared_secret(adv, "c0rrect-horse", timezone.now().date())
    assert result["notified"] == 6 and result["former"] == []
    reads = [q for q in ctx.captured_queries if 'FROM "credentials_signedagreement"' in q["sql"]]
    assert len(reads) <= 2, [q["sql"] for q in reads]


# ------------------------------------------------- contact details follow the permission ---


def _reports_only():
    from apps.ops.capabilities import APP_LABEL

    level = Group.objects.create(name="reports_only")
    level.permissions.set(
        Permission.objects.filter(content_type__app_label=APP_LABEL, codename="view_reports")
    )
    return _user("rep@example.org", "reports_only", first_name="Rae", last_name="Ports")


def test_a_reports_only_level_gets_no_contact_details_from_the_member_roster():
    _user("mem@example.org", first_name="Mo", last_name="Member")
    c = Client()
    c.force_login(_reports_only())
    assert c.get("/members/roster/?format=csv").status_code == 200
    assert c.get("/members/roster/?format=csv&contacts=1").status_code == 404


def test_a_reports_only_level_sees_the_access_roster_without_contact_details():
    t = _template()
    mem = _user("mem@example.org", first_name="Mo", last_name="Member", callsign="N0MEM")
    mem.cell_phone = "5705550100"
    mem.save()
    _approved(mem, t, timezone.now().date() + dt.timedelta(days=100))
    c = Client()
    c.force_login(_reports_only())
    body = c.get("/credentials/access-rosters/").content.decode()
    assert ">N0MEM<" in body
    assert ">Contact<" not in body and "mem@example.org" not in body and "0100" not in body
    csv_body = c.get("/credentials/access-rosters/?format=csv").content.decode()
    assert "N0MEM" in csv_body
    assert "mem@example.org" not in csv_body and "0100" not in csv_body
    assert "institution_email" not in csv_body
    row = AuditLog.objects.get(action="report.access_rosters_exported")
    assert row.after["contacts"] is False
