"""A day on its own reads on the viewer's clock on a page (functional addendum A38), while the
ready-to-send invitation text and the signed agreement's PDF keep the UTC day."""

from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

import pytest
from django.template import Context, Template
from django.utils import timezone

from apps.ops import when

NY = ZoneInfo("America/New_York")
EVENING = datetime(2026, 11, 22, 1, 30, tzinfo=UTC)  # 8:30 PM on 21 Nov in New York


def test_an_instants_day_is_the_viewers_day_on_a_page():
    with timezone.override(NY):
        assert when.day(EVENING) == "21 Nov 2026"
        page = Template("{% load times %}{{ t|plain_day }}").render(Context({"t": EVENING}))
        assert page == "21 Nov 2026"
    with timezone.override(UTC):
        assert when.day(EVENING) == "22 Nov 2026"


def test_a_plain_date_is_the_same_day_everywhere():
    with timezone.override(NY):
        assert when.day(date(2026, 11, 22)) == "22 Nov 2026"


@pytest.mark.django_db
def test_the_ready_to_send_invitation_text_keeps_the_utc_day():
    from apps.accounts.models import Invitation, User
    from apps.accounts.services import invitation_text

    off = User.objects.create_user("off@example.org", "pw-Testing-123", groups=["officer"])
    inv = Invitation.objects.create(
        email="new@example.org", category="student", issued_by=off, expires_at=EVENING
    )
    with timezone.override(NY):
        assert "expires on 22 Nov 2026" in invitation_text(inv, "https://example.org")


@pytest.mark.django_db
def test_the_agreement_pdf_drawn_in_a_viewers_request_keeps_the_utc_day(monkeypatch):
    from apps.accounts.models import User
    from apps.credentials.models import SignedAgreement
    from apps.credentials.services import render_agreement_pdf
    from apps.credentials.tests.test_phase4 import _setup

    drawn = {}

    class Capture:
        def __init__(self, string, **kw):
            drawn["html"] = string

        def write_pdf(self, **kw):
            return b""

    monkeypatch.setattr("weasyprint.HTML", Capture)
    _, _, t_st, _ = _setup()
    mem = User.objects.create_user("mem@example.org", "pw-Testing-123", groups=["member"])
    a = SignedAgreement.objects.create(
        user=mem,
        template=t_st,
        credential=t_st.credential,
        signer_name="Mo Member",
        content_hash=t_st.content_hash,
    )
    SignedAgreement.objects.filter(pk=a.pk).update(signed_at=EVENING)
    a.refresh_from_db()
    with timezone.override(NY):  # the zone a request from New York runs in
        render_agreement_pdf(a)
    assert "as signed on 22 Nov 2026" in drawn["html"]
