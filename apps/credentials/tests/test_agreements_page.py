"""FR-90: agreements added and edited in the interface (FR-21, FR-30)."""

import datetime as dt
import io

import pytest
from django.core.management import call_command
from django.test import Client
from django.utils import timezone

from apps.accounts.models import User
from apps.credentials.models import AgreementTemplate
from apps.ops.models import AuditLog

pytestmark = pytest.mark.django_db


@pytest.fixture
def sysadmin():
    call_command("club_import", stdout=io.StringIO())  # credential types and the categories
    u = User.objects.create_user(
        "sa@example.org", "pw-Testing-123", is_superuser=True, first_name="A", last_name="B"
    )
    c = Client()
    c.force_login(u)
    s = c.session
    s["acting_view"] = "sysadmin"
    s.save()
    return c


def _post(c, url, **fields):
    data = {"title": "Field Day Waiver", "audience": ["student"], "html": "<p>One.</p>"}
    data.update(fields)
    return c.post(url, data)


def test_a_member_cannot_open_it():
    call_command("club_import", stdout=io.StringIO())
    u = User.objects.create_user("m@example.org", "pw-Testing-123", groups=["member"])
    c = Client()
    c.force_login(u)
    assert c.get("/ops/agreements/").status_code == 404
    assert c.get("/ops/agreements/new/").status_code == 404


def test_add_then_change_publishes_versions_and_keeps_the_first(sysadmin):
    c = sysadmin
    assert c.get("/ops/agreements/").status_code == 200
    assert c.get("/ops/agreements/new/").status_code == 200
    r = _post(c, "/ops/agreements/new/", credential="station_access")
    assert r.status_code == 302, r.content
    v1 = AgreementTemplate.objects.get(key="field_day_waiver")
    assert (v1.version, v1.source, v1.audience) == (1, "interface", ["student"])
    assert AuditLog.objects.filter(action="agreement.published").count() == 1
    assert c.get("/ops/agreements/field_day_waiver/").status_code == 200

    # The same name again is refused, not a second agreement under the same key.
    r = _post(c, "/ops/agreements/new/", credential="station_access")
    assert r.status_code == 200 and b"already an agreement" in r.content

    # Re-spaced by the editor, same words: no new version, and the title change is kept.
    r = _post(c, "/ops/agreements/field_day_waiver/", title="Waiver", html="\n<p>One.</p>\n\n")
    assert r.status_code == 302
    assert AgreementTemplate.objects.filter(key="field_day_waiver").count() == 1
    assert AgreementTemplate.objects.get(key="field_day_waiver").title == "Waiver"

    # A re-sign date in the past would end every earlier approval tonight: refused.
    yesterday = timezone.now().date() - dt.timedelta(days=1)
    r = _post(c, "/ops/agreements/field_day_waiver/", html="<p>Two.</p>", resign_by=yesterday)
    assert r.status_code == 200 and b"from today on" in r.content
    assert AgreementTemplate.objects.filter(key="field_day_waiver").count() == 1

    later = timezone.now().date() + dt.timedelta(days=30)
    r = _post(c, "/ops/agreements/field_day_waiver/", html="<p>Two.</p>", resign_by=later)
    assert r.status_code == 302
    v1.refresh_from_db()
    v2 = AgreementTemplate.objects.get(key="field_day_waiver", is_current=True)
    assert not v1.is_current and v1.html == "<p>One.</p>", "the signed version is untouched"
    assert (v2.version, v2.resign_by, v2.credential_id) == (2, later, v1.credential_id)


def test_a_past_date_carried_over_onto_new_text_is_refused(sysadmin):
    """The form shows the current version's re-sign date. Sent back with changed text, it would
    become the new version's date and, being past, end every earlier approval at once."""
    c = sysadmin
    _post(c, "/ops/agreements/new/", credential="station_access")
    later = timezone.now().date() + dt.timedelta(days=5)
    _post(c, "/ops/agreements/field_day_waiver/", html="<p>Two.</p>", resign_by=later)
    v2 = AgreementTemplate.objects.get(key="field_day_waiver", is_current=True)
    v2.resign_by = timezone.now().date() - dt.timedelta(days=3)  # time has passed
    v2.save()
    r = _post(c, "/ops/agreements/field_day_waiver/", html="<p>One.</p>", resign_by=v2.resign_by)
    assert r.status_code == 200 and b"from today on" in r.content
    # With the text unchanged, the date stands as it is and the title still saves.
    r = _post(
        c,
        "/ops/agreements/field_day_waiver/",
        html="<p>Two.</p>",
        title="W",
        resign_by=v2.resign_by,
    )
    assert r.status_code == 302
    assert AgreementTemplate.objects.get(key="field_day_waiver", is_current=True).version == 2


def test_saving_an_imported_one_untouched_leaves_it_the_files(sysadmin):
    t = AgreementTemplate.objects.filter(is_current=True).order_by("key").first()
    r = sysadmin.post(
        f"/ops/agreements/{t.key}/",
        {"title": t.title, "audience": t.audience, "html": t.html + "\n"},
    )
    assert r.status_code == 302
    t.refresh_from_db()
    assert t.is_current and t.source == "import"


def test_a_draft_waits_unseen_until_it_is_published(sysadmin):
    from apps.credentials.models import AgreementDraft

    c = sysadmin
    # A new agreement, drafted: no version exists, the list shows it as not yet published.
    r = _post(c, "/ops/agreements/new/", credential="station_access", action="draft")
    assert r.status_code == 302
    assert not AgreementTemplate.objects.filter(key="field_day_waiver").exists()
    assert b"not yet published" in c.get("/ops/agreements/").content
    assert b"One." in c.get("/ops/agreements/field_day_waiver/").content
    r = _post(c, "/ops/agreements/new/", credential="station_access", action="draft")
    assert b"already an agreement" in r.content, "a draft's name is taken too"

    r = _post(c, "/ops/agreements/field_day_waiver/", credential="station_access")
    assert r.status_code == 302
    assert AgreementTemplate.objects.get(key="field_day_waiver").version == 1
    assert not AgreementDraft.objects.exists()

    # A published one, drafted: members keep version 1, the page opens on the draft.
    r = _post(c, "/ops/agreements/field_day_waiver/", html="<p>Draft two.</p>", action="draft")
    assert r.status_code == 302
    v1 = AgreementTemplate.objects.get(key="field_day_waiver", is_current=True)
    assert v1.version == 1 and v1.html == "<p>One.</p>"
    page = c.get("/ops/agreements/field_day_waiver/").content
    assert b"Draft two." in page and b"Members see version 1" in page

    r = _post(c, "/ops/agreements/field_day_waiver/", html="<p>Draft two.</p>")
    assert AgreementTemplate.objects.get(key="field_day_waiver", is_current=True).version == 2
    assert not AgreementDraft.objects.exists()


def test_discarding_a_draft(sysadmin):
    from apps.credentials.models import AgreementDraft

    c = sysadmin
    _post(c, "/ops/agreements/new/", credential="station_access")
    _post(c, "/ops/agreements/field_day_waiver/", html="<p>Two.</p>", action="draft")
    r = c.post("/ops/agreements/field_day_waiver/", {"action": "discard"})
    assert r.status_code == 302 and r["Location"].endswith("/ops/agreements/field_day_waiver/")
    assert not AgreementDraft.objects.exists()
    assert AgreementTemplate.objects.get(key="field_day_waiver", is_current=True).version == 1
    assert AuditLog.objects.filter(action="agreement.draft_discarded").count() == 1

    # Never published: discarding it leaves nothing, and its page is gone.
    _post(c, "/ops/agreements/new/", title="Other", credential="station_access", action="draft")
    r = c.post("/ops/agreements/other/", {"action": "discard"})
    assert r["Location"].endswith("/ops/agreements/")
    assert c.get("/ops/agreements/other/").status_code == 404


def test_a_credential_added_on_its_page_can_be_signed_for_at_once(sysadmin):
    """FR-18, A54, A56: the credentials page is what agreements choose from, at once."""
    from apps.credentials.models import CredentialType

    c = sysadmin
    c.post(
        "/ops/lists/credentials/new/",
        {"label": "Tower climbing", "established_by": "agreement", "default_expiry": "one_year"},
    )
    assert CredentialType.objects.get(key="tower_climbing").established_by == "agreement"
    assert b"Tower climbing" in c.get("/ops/agreements/new/").content
    c.post(
        "/ops/lists/credentials/station_access/",
        {"label": "Station key", "default_expiry": "one_year"},
    )
    assert CredentialType.objects.get(key="station_access").label == "Station key"


def test_a_new_agreement_offers_only_the_clubs_credentials(sysadmin):
    from apps.credentials.models import CredentialType

    CredentialType.objects.get_or_create(
        key="key_fob", defaults={"label": "Key fob", "established_by": "agreement"}
    )
    page = sysadmin.get("/ops/agreements/new/").content.decode()
    assert 'value="station_access"' in page
    assert 'value="key_fob"' not in page


def test_an_agreement_without_text_says_so(sysadmin):
    r = _post(sysadmin, "/ops/agreements/new/", credential="station_access", html="")
    assert r.status_code == 200 and b"The agreement needs its text." in r.content


def test_a_draft_saved_by_an_initial_ends_its_sentence_once(sysadmin):
    """A short name with a last initial ends in a full stop ("A B."): the notice adds none."""
    _post(sysadmin, "/ops/agreements/new/", credential="station_access", action="draft")
    page = " ".join(sysadmin.get("/ops/agreements/field_day_waiver/").content.decode().split())
    assert "by A B. Members see nothing" in page and "B.." not in page


def test_a_member_reads_the_re_sign_date_as_the_app_writes_dates(sysadmin):
    from apps.credentials.models import SignedAgreement
    from apps.ops import when

    later = timezone.now().date() + dt.timedelta(days=30)
    _post(sysadmin, "/ops/agreements/new/", credential="station_access")
    v1 = AgreementTemplate.objects.get(key="field_day_waiver")
    _post(sysadmin, "/ops/agreements/field_day_waiver/", html="<p>Two.</p>", resign_by=later)
    m = User.objects.create_user("m@example.org", "pw-Testing-123", groups=["member"])
    m.category = "student"
    m.save()
    SignedAgreement.objects.create(
        user=m, template=v1, credential=v1.credential, signer_name="M", state="approved"
    )
    c = Client()
    c.force_login(m)
    page = c.get("/credentials/agreements/").content.decode()
    assert f"must be re-signed by {when.day(later)}." in page
