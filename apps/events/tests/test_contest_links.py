"""FR-37: the contest details' upload URL and log e-mail are links on the event page, so a value
that is not a web address or an e-mail address is refused on save and never drawn as a link."""

import pytest

from apps.events.models import Captaincy

from .test_manage import _as, _build

pytestmark = pytest.mark.django_db


def _captain(officer, member):
    ev = _build(_as(officer))
    Captaincy.objects.create(event=ev, user=member)
    return ev, _as(member)


def test_a_javascript_upload_url_is_not_linked_on_the_event_page(officer, member):
    ev, c = _captain(officer, member)
    c.post(f"/events/{ev.pk}/contest/", {"log_upload_url": "javascript:alert(1)"})
    body = c.get(f"/events/{ev.pk}/").content.decode()
    assert 'href="javascript:' not in body


def test_a_javascript_upload_url_is_refused(officer, member):
    ev, c = _captain(officer, member)
    r = c.post(f"/events/{ev.pk}/contest/", {"log_upload_url": "javascript:alert(1)"})
    assert "Must be a web address starting with http:// or https://." in r.content.decode()
    assert "javascript:alert(1)" not in c.get(f"/events/{ev.pk}/").content.decode()


def test_an_https_upload_url_is_saved_and_linked(officer, member):
    ev, c = _captain(officer, member)
    url = "https://logs.example.org/upload"
    c.post(f"/events/{ev.pk}/contest/", {"log_upload_url": url})
    assert f'<a href="{url}">{url}</a>' in c.get(f"/events/{ev.pk}/").content.decode()


def test_a_bad_log_email_is_refused(officer, member):
    ev, c = _captain(officer, member)
    r = c.post(f"/events/{ev.pk}/contest/", {"log_email": "javascript:alert(1)"})
    assert "Must be an e-mail address." in r.content.decode()
    assert "mailto:javascript" not in c.get(f"/events/{ev.pk}/").content.decode()


def test_a_stored_javascript_upload_url_is_shown_as_text(officer, member):
    """A value saved before the check is drawn as plain text, never as a link."""
    ev, c = _captain(officer, member)
    ev.contest_fields = {"log_upload_url": "JavaScript:alert(1)"}
    ev.save(update_fields=["contest_fields"])
    body = c.get(f"/events/{ev.pk}/").content.decode()
    assert "<dd>JavaScript:alert(1)</dd>" in body
    assert 'href="JavaScript:' not in body


def test_a_refused_save_comes_back_with_everything_typed_and_saves_nothing(officer, member):
    """docs/INTERFACE.md, Forms: the step comes back with the error beside its field and every
    value the captain typed, and nothing is saved."""
    ev, c = _captain(officer, member)
    posted = {
        "calendar_ref": "4321",
        "exchange": "RST + serial",
        "log_upload_url": "https://logs.example.org/upload",
        "log_email": "logs@contest",
    }
    r = c.post(f"/events/{ev.pk}/contest/", posted, HTTP_HX_REQUEST="true")
    body = r.content.decode()
    assert r.status_code == 200
    for value in posted.values():
        assert f'value="{value}"' in body, value
    field = body.split('for="cf-log_email"', 1)[1].split("</div>", 1)[0]
    assert (
        '<span class="fielderror" id="cf-log_email_error">Must be an e-mail address.</span>'
        in field
    )
    ev.refresh_from_db()
    assert ev.contest_fields == {} and ev.calendar_ref is None
