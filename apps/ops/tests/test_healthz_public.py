"""/healthz (TR-33): a visitor learns only whether the database answers; the job and mail detail
goes to a sysadmin, and to a request made straight to the application server."""

import pytest
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext

from apps.accounts.models import User

pytestmark = pytest.mark.django_db

# What the web server in front adds to every request it passes on: a visitor cannot remove it.
PROXIED = {"REMOTE_ADDR": "", "HTTP_X_REAL_IP": "203.0.113.7", "HTTP_X_FORWARDED_PROTO": "https"}


def test_a_visitor_gets_only_the_database_answer_from_one_cheap_query():
    with CaptureQueriesContext(connection) as queries:
        r = Client(**PROXIED).get("/healthz")
    assert r.status_code == 200 and r.json() == {"db": "ok"}
    assert len(queries) <= 2


def test_a_request_straight_to_the_application_server_gets_the_detail():
    body = Client(REMOTE_ADDR="").get("/healthz").json()
    assert body["db"] == "ok" and "jobs" in body and "stale_jobs" in body
    assert "outbox_failed_24h" in body and "email_delivery" in body


def test_a_sysadmin_through_the_web_server_gets_the_detail():
    s = User.objects.create_user("sys@example.org", "pw-Testing-123")
    s.is_superuser = True
    s.save()
    c = Client(**PROXIED)
    c.force_login(s)
    session = c.session
    session["acting_view"] = "sysadmin"
    session.save()
    body = c.get("/healthz").json()
    assert "jobs" in body and "outbox_failed_24h" in body


def test_a_member_through_the_web_server_gets_only_the_database_answer():
    m = User.objects.create_user("mem@example.org", "pw-Testing-123", groups=["member"])
    c = Client(**PROXIED)
    c.force_login(m)
    assert c.get("/healthz").json() == {"db": "ok"}
