"""Two-step verification is asked for, not inferred from a key.

Adding a passkey used to stop the next sign-in at a prompt for an authenticator code never
enrolled. Two-step verification is explicit and optional per member, and a club can make it
mandatory.

The sign-in library asks for a second factor whenever an account holds any enrolled
authenticator. Here the second step happens because the member turned it on, or because the club
requires it of their access group.
"""

import pytest
from allauth.mfa.models import Authenticator
from django.core.management import call_command
from django.test import Client

from apps.accounts.models import User
from apps.ops.config import set_setting
from apps.ops.models import AuditLog

pytestmark = pytest.mark.django_db
PASSWORD = "a-Long-Password-77!"


@pytest.fixture(autouse=True)
def club():
    call_command("club_import")


def _member(address="mem@example.org", groups=("member",), **extra):
    extra.setdefault("first_name", "Mem")
    extra.setdefault("last_name", "Ber")
    return User.objects.create_user(address, PASSWORD, groups=list(groups), **extra)


def _key(user):
    """A passkey on the account, as the library records one."""
    return Authenticator.objects.create(
        user=user, type=Authenticator.Type.WEBAUTHN, data={"name": "Test key", "credential": {}}
    )


SECOND_STEP = "/accounts/2fa/authenticate/"


def _sign_in(address="mem@example.org"):
    """Sign in and stop at the first redirect. The page behind the second step is the library's
    own and parses the stored credential, which a test key cannot satisfy; where it sends you is
    what these tests are about."""
    client = Client()
    return client, client.post("/accounts/login/", {"login": address, "password": PASSWORD})


def test_a_key_on_its_own_does_not_ask_for_a_second_step():
    """Adding a key used to turn on a second step nobody asked for."""
    _key(_member())
    client, response = _sign_in()
    assert response.status_code == 302 and SECOND_STEP not in response["Location"]
    assert client.session.get("_auth_user_id"), "signed in, with the password alone"


def test_turning_it_on_makes_sign_in_ask():
    member = _member()
    _key(member)
    client, _ = _sign_in()
    client.post("/me/two-step/", {"state": "on"})
    member.refresh_from_db()
    assert member.two_factor_enabled and member.two_factor_enabled_at
    assert AuditLog.objects.filter(action="two_factor.enabled").exists()

    client, response = _sign_in()
    assert response["Location"] == SECOND_STEP, "the second step, because it was asked for"
    assert not client.session.get("_auth_user_id"), "and not signed in until it is answered"


def test_turning_it_on_needs_something_to_answer_with():
    member = _member()
    client, _ = _sign_in()
    response = client.post("/me/two-step/", {"state": "on"}, follow=True)
    member.refresh_from_db()
    assert not member.two_factor_enabled
    assert b"Add an authenticator app or a passkey first" in response.content
    assert response.request["PATH_INFO"] == "/accounts/2fa/", "and it takes you there"


def test_turning_it_off_leaves_the_keys_alone():
    member = _member()
    _key(member)
    member.two_factor_enabled = True
    member.save(update_fields=["two_factor_enabled"])
    client = Client()
    client.force_login(member)
    r = client.post("/me/two-step/", {"state": "off"})
    member.refresh_from_db()
    assert "/accounts/reauthenticate/" in r["Location"] and member.two_factor_enabled, (
        "a session alone does not take the second factor away"
    )
    assert client.get("/me/two-step/").status_code == 405, "nor does opening it as a link"
    member.refresh_from_db()
    assert member.two_factor_enabled
    client.post(
        "/accounts/reauthenticate/",
        {"password": PASSWORD, "next": f"/members/{member.pk}/edit/#security"},
    )
    client.post("/me/two-step/", {"state": "off"})
    member.refresh_from_db()
    assert not member.two_factor_enabled
    assert Authenticator.objects.filter(user=member).count() == 1, "the key is still there"
    assert AuditLog.objects.filter(action="two_factor.disabled").exists()

    client, response = _sign_in()
    assert SECOND_STEP not in response["Location"], "nothing is asked for any more"


def test_a_club_can_require_it_of_an_access_group():
    """A club can require it for certain permission levels."""
    from apps.accounts import mfa

    officer = _member("off@example.org", groups=["officer"])
    member = _member()
    set_setting(None, "security.two_factor_required_groups", ["officer"])

    assert mfa.is_required(officer) and not mfa.is_required(member)

    client = Client()
    client.force_login(officer)
    response = client.post("/me/two-step/", {"state": "off"}, follow=True)
    officer.refresh_from_db()
    assert b"requires two-step verification" in response.content
    assert mfa.is_required(officer), "and it stays required"


def test_a_required_account_is_told_before_it_is_stopped():
    """The grace period: told for a fortnight, then made to set it up."""
    import datetime as dt

    from django.utils import timezone

    from apps.accounts import mfa

    officer = _member("off@example.org", groups=["officer"])
    set_setting(None, "security.two_factor_required_groups", ["officer"])
    set_setting(None, "security.two_factor_grace_days", 14)

    officer.two_factor_enabled_at = timezone.now()
    officer.save(update_fields=["two_factor_enabled_at"])
    when = mfa.deadline(officer)
    assert when and when - timezone.now() > dt.timedelta(days=13)

    body = Client()
    body.force_login(officer)
    page = body.get(f"/members/{officer.pk}/").content.decode()
    assert (
        "<strong>Off</strong>, required for your access level" in page
    )  # nothing to answer with yet
    assert "Sign-in asks for your password alone." in page
    assert f"{when.day} {when:%b %Y}" in page, "the date it stops being optional"  # 21 Nov 2026

    _key(officer)
    assert mfa.deadline(officer) is None, "enrolled, so there is nothing to count down to"
    page = body.get(f"/members/{officer.pk}/").content.decode()
    assert "<strong>On</strong>, required for your access level" in page  # and sign-in now asks


def test_the_sysadmin_flag_counts_where_the_club_names_it():
    from apps.accounts import mfa

    sysadmin = _member("sys@example.org", groups=[], is_superuser=True)
    set_setting(None, "security.two_factor_required_groups", ["sysadmin"])
    assert mfa.is_required(sysadmin)
    set_setting(None, "security.two_factor_required_groups", ["advisor"])
    assert not mfa.is_required(sysadmin)


def _totp(user):
    return Authenticator.objects.create(
        user=user, type=Authenticator.Type.TOTP, data={"secret": "not-a-real-secret"}
    )


def test_the_second_step_asks_for_the_code_when_that_is_what_is_enrolled():
    member = _member()
    _totp(member)
    member.two_factor_enabled = True
    member.save(update_fields=["two_factor_enabled"])
    client, response = _sign_in()
    page = client.get(response["Location"]).content.decode()
    assert "code from your authenticator app" in page
    assert "Use a passkey" not in page, "nothing is offered that this account cannot do"


def test_the_second_step_leads_with_the_key_when_that_is_what_is_enrolled(monkeypatch):
    """A key and no authenticator app: the library's own page led with a code box that could not
    be filled; this one leads with the key and offers the recovery codes second.
    """
    from allauth.mfa.webauthn.internal import auth as webauthn_auth

    monkeypatch.setattr(webauthn_auth, "begin_authentication", lambda user: {})
    member = _member()
    _key(member)
    Authenticator.objects.create(
        user=member, type=Authenticator.Type.RECOVERY_CODES, data={"migrated_codes": []}
    )
    member.two_factor_enabled = True
    member.save(update_fields=["two_factor_enabled"])

    client, response = _sign_in()
    page = client.get(response["Location"]).content.decode()
    assert page.index("Use a passkey") < page.index("recovery code"), "the passkey comes first"
    assert "code from your authenticator app" not in page


def test_a_required_account_is_sent_to_enroll_once_the_grace_period_lapses():
    import datetime as dt

    from django.utils import timezone

    officer = _member("off@example.org", groups=["officer"])
    set_setting(None, "security.two_factor_required_groups", ["officer"])
    set_setting(None, "security.two_factor_grace_days", 14)

    client = Client()
    client.force_login(officer)
    assert client.get("/").status_code == 200, "told, not stopped, on the first day"
    officer.refresh_from_db()
    assert officer.two_factor_enabled_at, "the countdown starts when the account is first told"

    officer.two_factor_enabled_at = timezone.now() - dt.timedelta(days=15)
    officer.save(update_fields=["two_factor_enabled_at"])
    response = client.get("/", follow=True)
    assert response.request["PATH_INFO"] == "/accounts/2fa/", "sent to enroll"
    assert b"requires two-step verification" in response.content
    assert client.get("/accounts/2fa/totp/activate/").status_code in (200, 302), (
        "and the pages that let them enroll still open"
    )

    _key(officer)
    assert client.get("/").status_code == 200, "enrolled, so the club has what it asked for"


def test_turning_it_off_and_later_being_required_still_gets_the_grace_period():
    import datetime as dt

    from django.utils import timezone

    member = _member()
    _key(member)
    client = Client()
    client.force_login(member)
    client.post("/me/two-step/", {"state": "on"})
    User.objects.filter(pk=member.pk).update(
        two_factor_enabled_at=timezone.now() - dt.timedelta(days=60)
    )
    client.post("/me/two-step/", {"state": "off"})
    client.post(
        "/accounts/reauthenticate/",
        {"password": PASSWORD, "next": f"/members/{member.pk}/edit/#security"},
    )
    client.post("/me/two-step/", {"state": "off"})
    Authenticator.objects.filter(user=member).delete()

    set_setting(None, "security.two_factor_required_groups", ["member"])
    set_setting(None, "security.two_factor_grace_days", 14)
    response = client.get("/", follow=True)
    assert response.request["PATH_INFO"] != "/accounts/2fa/", "told, not stopped, on the first day"


def test_switching_it_on_again_does_not_restart_a_required_accounts_grace_period():
    import datetime as dt

    from django.utils import timezone

    member = _member()
    set_setting(None, "security.two_factor_required_groups", ["member"])
    started = timezone.now() - dt.timedelta(days=10)
    User.objects.filter(pk=member.pk).update(two_factor_enabled_at=started)
    _key(member)
    client = Client()
    client.force_login(member)
    client.post("/me/two-step/", {"state": "on"})
    member.refresh_from_db()
    assert member.two_factor_enabled and member.two_factor_enabled_at == started


def test_switching_it_off_is_finished_by_switching_it_off_again_never_by_a_link():
    member = _member()
    _key(member)
    member.two_factor_enabled = True
    member.save(update_fields=["two_factor_enabled"])
    client = Client()
    client.force_login(member)
    r = client.post("/me/two-step/", {"state": "off"})
    r = client.post(r["Location"], {"password": PASSWORD})
    assert r["Location"] == f"/members/{member.pk}/edit/#security", "back to the switch"
    client.get("/me/two-step/")
    member.refresh_from_db()
    assert member.two_factor_enabled, "opening a link changes nothing"
    client.post("/me/two-step/", {"state": "off"})
    member.refresh_from_db()
    assert not member.two_factor_enabled


def test_a_passkey_sign_in_is_not_remembered_on_the_device():
    """A passkey asks nobody "remember this device", so the session ends with the browser and
    the 12-hour idle rule holds. allauth's passkey view ends in `perform_login`, as here."""
    from allauth.account.internal.flows.login import perform_login
    from allauth.account.models import Login
    from allauth.core import context
    from django.contrib.auth.models import AnonymousUser
    from django.contrib.messages.storage.fallback import FallbackStorage
    from django.contrib.sessions.backends.db import SessionStore
    from django.test import RequestFactory

    member = _member()
    request = RequestFactory().get("/accounts/2fa/webauthn/login/")
    request.session, request.user = SessionStore(), AnonymousUser()
    request._messages = FallbackStorage(request)
    with context.request_context(request):
        perform_login(request, Login(user=member))
    assert request.session["_auth_user_id"] == str(member.pk)
    assert request.session.get_expire_at_browser_close()
