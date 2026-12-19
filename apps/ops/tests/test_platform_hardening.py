"""What the platform keeps safe whatever database, admin or log a club runs on: the audit log's
indexes (TR-21), the backup on Postgres (TR-22), the legal hold in retention (TR-28), the admin's
read-only fields, and what a log line may hold (TR-33)."""

import datetime as dt
import io
import logging
import os
import shutil
import tarfile
from unittest import mock

import pytest
from django.contrib import admin
from django.core import mail
from django.core.management import call_command
from django.db import connection
from django.test import Client, RequestFactory, override_settings
from django.utils import timezone

from apps.accounts.models import Guardianship, Invitation, User
from apps.comms.backends import GatedSMTPBackend
from apps.comms.models import Outbox
from apps.credentials.models import SignedAgreement
from apps.events.models import Event, Location, Position, ResponsibleAdult, SignUp
from apps.events.services.slots import generate_slots
from apps.factories import UserFactory
from apps.ops.models import AuditLog
from apps.ops.retention import apply

pytestmark = pytest.mark.django_db

on_sqlite = pytest.mark.skipif(connection.vendor != "sqlite", reason="SQLite's plan format")
on_postgres = pytest.mark.skipif(connection.vendor != "postgresql", reason="Postgres only")


# --- the audit log's lookups use an index --------------------------------------------------


@on_sqlite
@pytest.mark.parametrize(
    "lookup",
    [
        # the sign-in lockout's "told already" check
        lambda: AuditLog.objects.filter(
            action="account.locked_out", subject_type="User", subject_id="7", at__gte=timezone.now()
        ),
        # an account's "set by" lines, newest first
        lambda: AuditLog.objects.filter(subject_type="User", subject_id="7"),
        # a whole kind of entry, as the permission levels and the shared secret read it
        lambda: AuditLog.objects.filter(action="group.capabilities_changed"),
        # the audit page, newest first
        lambda: AuditLog.objects.all()[:50],
    ],
)
def test_the_audit_log_s_lookups_do_not_read_the_whole_table(lookup):
    plan = lookup().explain()
    reads = [line for line in plan.splitlines() if "ops_auditlog" in line]
    assert reads and all("INDEX" in line for line in reads), plan


# --- the backup on Postgres ------------------------------------------------------------------


@on_postgres
@pytest.mark.django_db(transaction=True)  # pg_dump reads through its own connection
def test_the_backup_on_postgres_holds_a_dump_of_the_database(tmp_path, monkeypatch):
    if shutil.which("pg_dump") is None:
        pytest.skip("no pg_dump on PATH")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "age").write_text("#!/bin/sh\ncat\n")  # passes the tar through unencrypted
    (bin_dir / "age").chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ['PATH']}")
    out = tmp_path / "backup"
    out.mkdir()
    UserFactory(first_name="Kept")
    with override_settings(
        BACKUP_DIR=out, BACKUP_AGE_RECIPIENT="age1fixture", MEDIA_ROOT=tmp_path / "none"
    ):
        call_command("backup_nightly", now="2026-11-13T02:30:00+00:00")
    (archive,) = out.glob("*.tar.age")
    with tarfile.open(fileobj=io.BytesIO(archive.read_bytes())) as tar:
        dump = tar.extractfile("ops.dump").read()
    assert dump.startswith(b"PGDMP")  # pg_dump's custom format, read by pg_restore
    assert User._meta.db_table.encode() in dump


# --- retention and the legal hold ------------------------------------------------------------


def test_retention_keeps_everything_of_an_account_under_legal_hold():
    """Each of the three sweeps skips a held account; the same records of an account not held
    are swept, so the test reaches every sweep."""
    now = timezone.now()
    ev = Event.objects.create(title="Old Contest", state="completed")
    ev.start, ev.end = now - dt.timedelta(days=400), now - dt.timedelta(days=400, hours=-1)
    ev.save(update_fields=["start", "end"])
    pos = Position.objects.create(
        location=Location.objects.create(event=ev, name="Hut"), name="Run"
    )
    slot = generate_slots(ev, [pos], minutes=60)[0]

    def records(user):
        message = Outbox.objects.create(
            user=user, category="account", subject="Hello", body_html="<p>hi</p>"
        )
        Outbox.objects.filter(pk=message.pk).update(created=now - dt.timedelta(days=400))
        adult = ResponsibleAdult.objects.create(
            signup=SignUp.objects.create(slot=slot, user=user, role="operator"), name="Pat Lane"
        )
        link = Guardianship.objects.create(
            minor=user, guardian=UserFactory(), relationship="parent", active=False
        )
        return message, adult, link

    held = records(UserFactory(legal_hold=True))  # an adult now: the guardian link has ended
    free = records(UserFactory())

    apply(now)

    message, adult, link = held
    message.refresh_from_db()
    link.refresh_from_db()
    assert message.body_html == "<p>hi</p>"
    assert ResponsibleAdult.objects.filter(pk=adult.pk).exists()
    assert link.relationship == "parent"

    message, adult, link = free
    message.refresh_from_db()
    link.refresh_from_db()
    assert message.body_html == ""
    assert not ResponsibleAdult.objects.filter(pk=adult.pk).exists()
    assert link.relationship == ""


# --- the admin cannot change what the application audits ------------------------------------


@pytest.mark.parametrize(
    ("model", "fields", "make"),
    [
        (User, {"category", "club_positions", "legal_hold"}, lambda: UserFactory()),
        (
            SignedAgreement,
            {"state", "approver", "approved_at", "decision_reason"},
            lambda: SignedAgreement(),
        ),
        (Invitation, {"token", "mail_token"}, lambda: Invitation()),
    ],
)
def test_the_admin_shows_but_cannot_change_audited_fields(model, fields, make):
    request = RequestFactory().get("/")
    assert fields <= set(admin.site._registry[model].get_readonly_fields(request, make()))


# --- what a log line may hold ----------------------------------------------------------------


def test_a_server_error_on_a_token_link_logs_the_route_not_the_token(caplog):
    token = "a-live-invitation-token-9f2c"
    with mock.patch("apps.accounts.views_entry._link_or_page", side_effect=RuntimeError("bug")):
        response = Client(raise_request_exception=False).get(f"/join/{token}/")
    assert response.status_code == 500
    lines = [r for r in caplog.records if r.name == "django.request"]
    assert lines, "the error is still logged"
    assert all(token not in r.getMessage() for r in lines)
    assert "/join/<str:token>/" in lines[0].getMessage()


def test_mail_held_back_while_delivery_is_off_logs_no_address_or_subject(caplog):
    caplog.set_level(logging.INFO, logger="apps.comms.backends")
    message = mail.EmailMessage(
        "Dana Reyes lost access", "body", "ops@example.org", ["dana@example.org"]
    )
    assert GatedSMTPBackend().send_messages([message]) == 0
    logged = " ".join(r.getMessage() for r in caplog.records)
    assert "1" in logged
    assert "dana@example.org" not in logged and "Dana" not in logged
