"""Audit tests for the account surface: invitation-only, gates, and what pages show."""

import datetime as dt
import re

import pytest
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import Client
from django.utils import timezone

from apps.accounts.models import Invitation, User
from apps.accounts.services import create_invitation, issue_temporary_password

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def club():
    call_command("club_import")


def officer():
    return User.objects.create_user(
        "off@example.org",
        "x",
        first_name="Off",
        last_name="Icer",
        groups=["officer"],
        category="faculty",
    )


def test_login_page_has_no_signup_link_or_wording():
    body = Client().get("/accounts/login/").content.decode()
    assert "Sign in" in body
    assert "sign up" not in body.lower()
    assert "/accounts/signup/" not in body
    assert "Forgot your password?" in body


def test_signup_route_is_closed():
    r = Client().get("/accounts/signup/")
    assert r.status_code == 200 and b"by invitation" in r.content
    r = Client().post(
        "/accounts/signup/",
        {"email": "x@example.org", "password1": "abcdefghijk1", "password2": "abcdefghijk1"},
    )
    assert r.status_code in (200, 405) and User.objects.by_address("x@example.org").count() == 0


def test_admin_login_goes_through_allauth():
    r = Client().get("/admin/login/")
    assert r.status_code == 302 and r["Location"].startswith("/accounts/login/")


def test_api_docs_require_login():
    r = Client().get("/api/v1/docs")
    assert r.status_code == 302 and "/accounts/login/" in r["Location"]


def test_password_reset_page_explains_when_email_off():
    body = Client().get("/accounts/password/reset/").content.decode()
    assert (
        "club officer" in body and "<form" not in body.split("<h1")[1].split("Back to sign in")[0]
    )


def test_invitation_accept_admits_member_at_once():
    inv = create_invitation(officer(), "new@example.org", "student")
    c = Client()
    r = c.get(f"/me/invite/{inv.token}/")
    assert r.status_code == 200
    r = c.post(
        f"/me/invite/{inv.token}/",
        {
            "callsign": "n0new",
            "first_name": "New",
            "last_name": "Member",
            "password1": "a-long-password-123",
            "password2": "a-long-password-123",
            "consent": "on",
        },
    )
    assert r.status_code == 302 and r["Location"] == "/"
    u = User.objects.by_address("new@example.org").get()
    assert u.in_group("member") and u.category == "student" and u.callsign == "N0NEW"
    assert u.license.status == "unverified"  # not in the local ULS table yet
    inv.refresh_from_db()
    assert inv.state == Invitation.State.COMPLETED and inv.accepted_by == u
    # single use
    assert c.get(f"/me/invite/{inv.token}/").status_code == 410


def test_the_joined_notice_names_the_callsign_and_the_fcc_s_name_for_it():
    """FR-76: the officers are told the callsign and the FCC's name, to catch a wrong one."""
    from apps.comms.models import Outbox
    from apps.credentials.models import UlsLicense

    UlsLicense.objects.create(
        callsign="N0JND",
        operator_class="General",
        status="active",
        licensee_name="Member, Joined N",
        first_name="Joined",
        last_name="Member",
    )
    off = officer()
    inv = create_invitation(off, "joined@example.org", "student")
    Client().post(
        f"/me/invite/{inv.token}/",
        {
            "callsign": "n0jnd",
            "first_name": "Joined",
            "last_name": "Member",
            "password1": "a-long-password-123",
            "password2": "a-long-password-123",
            "consent": "on",
        },
    )
    notice = Outbox.objects.get(user=off, subject__contains="joined")
    assert "N0JND" in notice.subject
    assert "under the name Member, Joined N" in notice.body_html


def test_a_signed_in_visitor_is_asked_to_sign_out_before_accepting_an_invitation():
    """An officer opening an invitation link from their own session saw the form inside it, and
    submitting it signed the browser into the new account, replacing theirs."""
    off = officer()
    adult = create_invitation(off, "new.adult@example.org", "student")
    minor = create_invitation(
        off, "kid2@example.org", "student", is_minor=True, guardian_email="new.parent@example.org"
    )
    c = Client()
    c.force_login(off)
    for inv in (adult, minor):
        body = c.get(f"/me/invite/{inv.token}/").content.decode()
        assert "You are signed in as" in body and 'name="password1"' not in body, inv.email
    c.post(
        f"/me/invite/{adult.token}/",
        {
            "first_name": "New",
            "last_name": "Adult",
            "password1": "a-long-password-123",
            "password2": "a-long-password-123",
            "consent": "on",
        },
    )
    assert not User.objects.by_address("new.adult@example.org").exists()
    assert int(c.session["_auth_user_id"]) == off.pk, "the officer is still signed in as themselves"
    # Sign out and continue comes straight back to the invitation, now with its form
    from django.urls import reverse

    r = c.post(reverse("account_logout"), {"next": f"/me/invite/{adult.token}/"})
    assert r["Location"] == f"/me/invite/{adult.token}/"
    assert 'name="password1"' in c.get(r["Location"]).content.decode()


def test_minor_invitation_is_addressed_to_the_guardian():
    inv = create_invitation(
        officer(), "kid@example.org", "student", is_minor=True, guardian_email="parent@example.org"
    )
    body = Client().get(f"/me/invite/{inv.token}/").content.decode()
    assert "under 18" in body and "parent@example.org" in body and "Your first name" in body


def test_an_account_in_no_group_is_signed_out():
    u = User.objects.create_user(
        "none@example.org", "x", first_name="No", last_name="Access", groups=[]
    )
    c = Client()
    c.force_login(u)
    if u.is_superuser:
        session = c.session  # acting at the raised level
        session["acting_view"] = "sysadmin"
        session.save()
    r = c.get("/")
    assert r.status_code == 302 and "/accounts/login/" in r["Location"]
    assert c.get("/").status_code == 302  # still out


def test_temporary_password_forces_change_and_expires():
    o = officer()
    u = User.objects.create_user(
        "tmp@example.org", "x", first_name="T", last_name="P", groups=["member"]
    )
    issue_temporary_password(o, u)
    c = Client()
    c.force_login(u)
    if u.is_superuser:
        session = c.session  # acting at the raised level
        session["acting_view"] = "sysadmin"
        session.save()
    r = c.get("/events/")
    assert r.status_code == 302 and r["Location"].startswith("/accounts/password/set/")
    assert c.get("/accounts/password/set/").status_code == 200
    u.temporary_password_expires = timezone.now() - dt.timedelta(hours=1)
    u.save()
    r = c.get("/events/")
    assert r.status_code == 302 and "/accounts/login/" in r["Location"]


def test_a_temporary_password_works_for_exactly_one_sign_in():
    """FR-7: the first sign-in spends it; that session sets the member's own
    password with no old one asked; a second sign-in with the temporary password is refused."""
    o = officer()
    u = User.objects.create_user(
        "once@example.org", "x", first_name="O", last_name="N", groups=["member"]
    )
    temporary = issue_temporary_password(o, u)
    first = Client()
    assert first.login(email="once@example.org", password=temporary)
    assert first.get("/events/")["Location"] == "/accounts/password/set/"
    assert not Client().login(email="once@example.org", password=temporary)
    r = first.post(
        "/accounts/password/set/",
        {"password1": "a-New-Long-Password-9", "password2": "a-New-Long-Password-9"},
    )
    assert r.status_code == 302 and r["Location"] == "/"
    u.refresh_from_db()
    assert not u.password_is_temporary
    assert Client().login(email="once@example.org", password="a-New-Long-Password-9")
    assert first.get("/events/").status_code == 200


def test_ten_failed_sign_ins_lock_the_account_and_tell_its_owner_once():
    """FR-99, TR-18: the account's own limit (10 in 5 minutes) locks it, even
    against the right password, and the owner is told once; the per-address limit tells nobody."""
    from apps.comms.models import Outbox

    owner = User.objects.create_user(
        "lock@example.org", "pw-Testing-123", groups=["member"], first_name="Lo", last_name="Ck"
    )
    c = Client()

    def attempt(n, password="not-the-password-1", login="lock@example.org"):
        return c.post(  # from many addresses, so the account's limit is the one met
            "/accounts/login/", {"login": login, "password": password}, HTTP_X_REAL_IP=f"10.0.0.{n}"
        )

    for n in range(10):
        attempt(n)
    told = Outbox.objects.filter(user=owner, category="security")
    assert not told.exists()
    assert "Too many failed" in attempt(10, "pw-Testing-123").content.decode()
    assert "_auth_user_id" not in c.session
    attempt(11)
    attempt(12)
    assert told.count() == 1 and "paused" in told.get().subject

    other = User.objects.create_user(
        "busy@example.org", "pw-Testing-123", groups=["member"], first_name="Bu", last_name="Sy"
    )
    for _ in range(7):  # under the account's own limit: nobody is told
        c.post(
            "/accounts/login/",
            {"login": "busy@example.org", "password": "nope-nope-nope-1"},
            HTTP_X_REAL_IP="10.9.9.9",
        )
    assert not Outbox.objects.filter(user=other, category="security").exists()


def test_a_failed_sign_in_is_counted_in_the_database_every_web_process_shares():
    """FR-99, TR-18: under the real settings the count is a row in the
    database, not one web worker's memory, and the row's key does not hold the address."""
    from django.db import connection
    from django.test import override_settings

    from config.settings import base

    with override_settings(CACHES=base.CACHES):
        call_command("createcachetable")  # the test database is made under the test settings
        Client().post(
            "/accounts/login/",
            {"login": "nobody@example.org", "password": "not-the-password-1"},
            HTTP_X_REAL_IP="10.7.7.7",
        )
        with connection.cursor() as cur:
            cur.execute("SELECT cache_key FROM cache")
            keys = [k for (k,) in cur.fetchall()]
    assert keys and not any("10.7.7.7" in k or "allauth" in k for k in keys)


def test_a_session_not_remembered_ends_after_12_hours_idle_and_a_remembered_one_does_not():
    """TR-17: the clock moved 13 hours past the last request signs out a
    session that was not remembered; a remembered one keeps its 14 days."""
    import time

    User.objects.create_user(
        "idle@example.org", "pw-Testing-123", groups=["member"], first_name="I", last_name="D"
    )

    def signed_in(remember):
        c = Client()
        form = {"login": "idle@example.org", "password": "pw-Testing-123"}
        c.post("/accounts/login/", {**form, **({"remember": "on"} if remember else {})})
        assert c.get("/").status_code == 200
        session = c.session
        session["seen_at"] = time.time() - 13 * 3600  # the clock, moved
        session.save()
        return c

    r = signed_in(remember=False).get("/")
    assert r.status_code == 302 and "/accounts/login/" in r["Location"]
    assert signed_in(remember=True).get("/").status_code == 200


def test_admin_add_user_page_renders_with_custom_forms():
    a = User.objects.create_user(
        "adm@example.org",
        "x",
        first_name="A",
        last_name="D",
        is_superuser=True,
    )
    c = Client()
    c.force_login(a)
    if a.is_superuser:
        session = c.session  # acting at the raised level
        session["acting_view"] = "sysadmin"
        session.save()
    add = c.get("/admin/accounts/user/add/")
    assert add.status_code == 200
    assert c.get("/admin/accounts/user/").status_code == 200
    change = c.get(f"/admin/accounts/user/{a.pk}/change/")
    assert change.status_code == 200
    # What an account may do changes on Edit profile, which audits it (FR-92), and not here
    # no level, no capability given to the account alone, no sysadmin switch.
    for field in ("groups", "user_permissions", "is_superuser"):
        assert f'name="{field}"' not in change.content.decode()
    assert 'name="groups"' not in add.content.decode()


def test_every_page_has_one_h1_and_labelled_inputs():
    a = User.objects.create_user(
        "a11y@example.org",
        "x",
        first_name="A",
        last_name="Y",
        is_superuser=True,
        category="faculty",
    )
    c = Client()
    c.force_login(a)
    if a.is_superuser:
        session = c.session  # acting at the raised level
        session["acting_view"] = "sysadmin"
        session.save()
    pages = [
        "/",
        "/events/",
        "/events/mine/",
        f"/members/{a.pk}/",  # your own profile, which /me/ forwards to
        "/me/invitations/",
        "/credentials/agreements/",
        "/credentials/approvals/",
        "/credentials/computer-password/",
    ]
    for p in pages + ["/accounts/login/", "/accounts/password/reset/", "/accounts/signup/"]:
        body = (c if p in pages else Client()).get(p).content.decode()
        assert len(re.findall(r"<h1[\s>]", body)) == 1, f"{p}: expected one h1"
        # every visible text/email/password input has an id referenced by a label or an aria-label
        for m in re.finditer(r"<input[^>]*type=\"(?:text|email|password|number|tel)\"[^>]*>", body):
            tag = m.group(0)
            idm = re.search(r'id="([^"]+)"', tag)
            assert idm, f"{p}: input without id: {tag}"
            assert f'for="{idm.group(1)}"' in body or "aria-label" in tag, (
                f"{p}: unlabelled input {idm.group(1)}"
            )


def test_real_login_post_works_behind_a_proxy_with_empty_remote_addr():
    """Production runs gunicorn on a unix socket: REMOTE_ADDR is empty and the visitor's address
    arrives in X-Real-IP from nginx. allauth's rate limiter must still find an IP (it raised
    PermissionDenied on the first live sign-in attempt)."""
    User.objects.create_user(
        "real@example.org",
        "a-long-password-123",
        first_name="R",
        last_name="L",
        groups=["member"],
    )
    c = Client()
    page = c.get("/accounts/login/", REMOTE_ADDR="", HTTP_X_REAL_IP="203.0.113.5")
    token = c.cookies["csrftoken"].value
    r = c.post(
        "/accounts/login/",
        {
            "csrfmiddlewaretoken": token,
            "login": "real@example.org",
            "password": "a-long-password-123",
        },
        REMOTE_ADDR="",
        HTTP_X_REAL_IP="203.0.113.5",
        HTTP_REFERER="http://testserver/accounts/login/",
    )
    assert r.status_code == 302, r.status_code
    assert c.get("/", REMOTE_ADDR="", HTTP_X_REAL_IP="203.0.113.5").status_code == 200
    assert page.status_code == 200


def test_password_reset_mail_comes_from_the_club_with_its_own_subject(settings):
    """allauth's own mail used Django's default sender and a "[host] …" subject (seen live); it now carries the club's sender and wording."""
    from django.core import mail

    from apps.ops.config import set_setting

    set_setting(None, "club.sending_address", "ops@example.org")
    set_setting(None, "club.sending_display_name", "Example Operations")
    set_setting(None, "club.short_name", "EXAMPLE")
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    u = User.objects.create_user("who@example.org", "pw-Testing-123", first_name="W", last_name="H")
    u.groups.set(Group.objects.filter(name="member"))
    u.save()
    Client().post("/accounts/password/reset/", {"email": "who@example.org"})
    assert len(mail.outbox) == 1
    m = mail.outbox[0]
    assert m.from_email == "Example Operations <ops@example.org>"
    assert m.subject == "Reset your EXAMPLE password"
    assert (
        "webmaster" not in m.body
        and "Hello from" not in m.body
        and "/accounts/password/reset/key/" in m.body
    )
    # HTML part: the link on readable text (a mail scanner rewrites only the href), drawn as a
    # table button inside the site's one mail layout, which Outlook renders faithfully
    html = [c for c, t in m.alternatives if t == "text/html"][0]
    assert "Reset my password</span></font></a>" in html and "/accounts/password/reset/key/" in html
    assert "EXAMPLE Operations</td>" in html and 'bgcolor="#' in html and "<table" in html
    # Like every message the club sends: a Date that says the club's offset rather than
    # Django's -0000, and the link to the notification settings under it (FR-81)
    set_setting(None, "club.timezone", "America/New_York")
    Client().post("/accounts/password/reset/", {"email": "who@example.org"})
    m = mail.outbox[1]
    assert m.message()["Date"][-5:] in ("-0400", "-0500")
    assert "/me/edit/#notifications" in m.body
    assert "your notification settings</a>" in [c for c, t in m.alternatives if t == "text/html"][0]


def test_password_changed_page_offers_sign_in(client):
    r = client.get("/accounts/password/reset/key/done/")
    assert (
        r.status_code == 200
        and b"Password changed" in r.content
        and b'href="/accounts/login/"' in r.content
    )


def test_password_reset_follows_the_addresses_that_sign_you_in(settings):
    """A confirmed address resets the account; one merely typed into a profile does not, and a
    stranger's address gets no mail at all. The page reads the same in every case."""
    from django.core import mail

    from apps.accounts import addresses

    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    u = User.objects.create_user("who@example.edu", "pw-Testing-123", first_name="W", last_name="H")
    addresses.add(u, "who.home@example.org")
    u.groups.set(Group.objects.filter(name="member"))
    u.save()
    c = Client()

    r = c.post("/accounts/password/reset/", {"email": "who.home@example.org"}, follow=True)
    assert b"Check your email" in r.content  # the same page either way
    assert len(mail.outbox) == 0  # not confirmed: it does not move a password

    addresses.mark_confirmed(u, "who.home@example.org")
    r = c.post("/accounts/password/reset/", {"email": "Who.Home@example.org"}, follow=True)
    assert b"Check your email" in r.content
    assert len(mail.outbox) == 1 and mail.outbox[0].to == ["who.home@example.org"]
    link = re.search(r"https?://\S+/accounts/password/reset/key/\S+/", mail.outbox[0].body).group(0)
    path = link[link.index("/accounts/") :]
    r = c.get(path, follow=True)
    assert r.status_code == 200 and b"Bad Token" not in r.content and b"password1" in r.content
    form_url = r.redirect_chain[-1][0]
    r = c.post(form_url, {"password1": "a-New-Password-123!", "password2": "a-New-Password-123!"})
    assert r.status_code == 302
    u.refresh_from_db()
    assert u.check_password("a-New-Password-123!")

    r = c.post("/accounts/password/reset/", {"email": "nobody@example.org"}, follow=True)
    assert b"Check your email" in r.content
    assert len(mail.outbox) == 1  # nothing sent to a stranger


def test_a_password_keeps_the_spaces_it_was_typed_with():
    """A password is a secret, not a name, so nothing trims it.

    Reported: "passwords exactly 12 characters long are not working, like
    'testme123456'. They are being required to be 13 characters or longer, even though it says
    the minimum is 12." Django's CharField strips by default, so a trailing space made twelve
    characters into eleven, refused with Django's own "at least 12 characters", and the value
    that reached set_password was not the one typed.
    """
    typed = "testme12345 "  # twelve characters, the last one a space
    assert len(typed) == 12
    off = officer()
    inv = create_invitation(off, "spaces@example.org", "student")
    c = Client()
    # The page says the rule before it refuses anything.
    assert "12 characters" in c.get(f"/me/invite/{inv.token}/").content.decode()
    r = c.post(
        f"/me/invite/{inv.token}/",
        {
            "first_name": "Spa",
            "last_name": "Ces",
            "callsign": "",
            "password1": typed,
            "password2": typed,
            "consent": "on",
        },
    )
    assert r.status_code == 302, "twelve characters refused"
    u = User.objects.by_address("spaces@example.org").get()
    assert u.check_password(typed)  # stored as typed, spaces and all
    assert not u.check_password(typed.strip())  # and not as something else

    # Eleven characters is still eleven, and the refusal names the rule.
    inv2 = create_invitation(off, "short@example.org", "student")
    c2 = Client()
    r = c2.post(
        f"/me/invite/{inv2.token}/",
        {
            "first_name": "Sh",
            "last_name": "Ort",
            "callsign": "",
            "password1": "elevenchar ",
            "password2": "elevenchar ",
            "consent": "on",
        },
    )
    assert r.status_code == 200 and "at least 12 characters" in r.content.decode()
    assert not User.objects.by_address("short@example.org").exists()


def test_an_open_invitation_keeps_its_link_on_the_list():
    """The link was shown once, on the card, and nowhere else.

    An officer who closed that card could only get another by pressing **Make a new link**,
    which withdrew the invitation already sent and emailed a second one. Every open row shows it
    now.
    """
    off = officer()
    inv = create_invitation(off, "keeps@example.org", "student")
    c = Client()
    c.force_login(off)
    body = c.get("/me/invitations/").content.decode()
    # The control is a glyph beside the link, so its name is for a screen reader.
    assert f"/me/invite/{inv.token}/" in body and "Copy the link for" in body

    # A revoked one has no live link to show.
    c.post(f"/me/invitations/{inv.pk}/", {"action": "revoke"})
    body = c.get("/me/invitations/").content.decode()
    assert f"/me/invite/{inv.token}/" not in body


def test_an_expired_invitation_reads_expired_with_no_link_and_offers_a_new_one():
    """FR-3: past its expiry a row reads Expired, shows no link, and offers
    Make a new link only; every row says whether it was emailed."""
    off = officer()
    inv = create_invitation(off, "late@example.org", "student")
    inv.expires_at = timezone.now() - dt.timedelta(minutes=1)
    inv.save(update_fields=["expires_at"])
    c = Client()
    c.force_login(off)
    row = re.search(
        r"<tr>(?:(?!</tr>).)*late@example\.org.*?</tr>",
        c.get("/me/invitations/").content.decode(),
        re.S,
    ).group(0)
    assert "Expired" in row and "Created" not in row
    assert (
        f"/me/invite/{inv.token}/" not in row and "Revoke" not in row and "Make a new link" in row
    )
    assert ("Emailed" in row) == bool(inv.emailed_at) and ("Link only" in row) == (
        not inv.emailed_at
    )
    c.post(f"/me/invitations/{inv.pk}/", {"action": "reissue"})
    inv.refresh_from_db()
    assert (
        inv.state == "revoked"
        and Invitation.objects.filter(email="late@example.org", state="created").exists()
    )


def test_the_ready_to_send_text_names_who_is_inviting():
    """FR-104: who is inviting, to what, the link, its expiry, the contact."""
    from apps.accounts.services import invitation_text

    off = officer()
    inv = create_invitation(off, "named@example.org", "student")
    text = invitation_text(inv, "https://site.example")
    assert text.startswith("Off Icer invites you to join") and f"/me/invite/{inv.token}/" in text


def test_a_dead_invitation_or_verify_link_offers_a_way_to_sign_in():
    """FR-100: a dead link says so and gives a route to sign in."""
    off = officer()
    inv = create_invitation(off, "used@example.org", "student")
    inv.state = "revoked"
    inv.save(update_fields=["state"])
    page = Client().get(f"/me/invite/{inv.token}/")
    assert page.status_code == 410 and 'href="/accounts/login/"' in page.content.decode()
    page = Client().get("/verify/not-a-real-token/")
    assert 'href="/accounts/login/"' in page.content.decode()


def test_a_name_that_does_not_match_the_fcc_says_what_to_do_and_links_there():
    """A warning that sends somebody somewhere carries a link there, and is said once: never a
    standing question and a flash message saying the same thing on one page.
    """
    from apps.credentials.models import UlsLicense

    UlsLicense.objects.create(
        callsign="N0DIF",
        operator_class="Extra",
        status="active",
        licensee_name="Other, Someone",
        first_name="Someone",
        last_name="Other",
    )
    inv = create_invitation(officer(), "mismatch@example.org", "student")
    c = Client()
    r = c.post(
        f"/me/invite/{inv.token}/",
        {
            "first_name": "Not",
            "last_name": "Thesame",
            "callsign": "n0dif",
            "password1": "a-long-password-123",
            "password2": "a-long-password-123",
            "consent": "on",
        },
        follow=True,
    )
    body = r.content.decode()
    # One warning about one fact. The standing question used to be repeated as a flash message
    # on the way in, so the first page a new member ever saw carried two of them.
    assert body.count("does not exactly match the name on your account") == 1
    assert "not counted as your license" in body, "it says what the callsign does until answered"
    assert 'href="/me/edit/#details"' in body and "your profile" in body
    # The question follows them until it is answered, rather than waiting on the profile page:
    # a callsign that counts for nothing is too consequential to hide there.
    for page in ("/", "/events/", "/me/"):
        assert "Is this you?" in c.get(page, follow=True).content.decode(), page
    c.post("/me/uls-name/", {"decision": "yes"})
    assert "Is this you?" not in c.get("/", follow=True).content.decode()


def test_no_password_field_anywhere_trims_what_was_typed():
    """The invariant behind the twelve-character report, held across the whole codebase.

    A plain CharField strips by default, which is right for a name and wrong for a secret: a
    password typed with a trailing space was shortened before it was validated, refused as too
    short, and stored as something other than what was typed. Every password field in the
    project is either built by `password_field` or says `strip=False` itself, so writing one the
    ordinary way cannot bring it back.

    Read from the source rather than by importing every module: importing the world to make an
    assertion leaves the world imported, and other tests have to live in it.
    """
    import re
    from pathlib import Path

    root = Path(__file__).resolve().parents[3] / "apps"
    offenders = []
    for path in sorted(root.rglob("*.py")):
        if "migrations" in path.parts or "tests" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        # Each field's source, from "CharField(" to the matching close, near a PasswordInput.
        for m in re.finditer(r"forms\.CharField\((?:[^()]|\([^()]*\))*\)", text, re.S):
            body = m.group(0)
            if "PasswordInput" in body and "strip=False" not in body:
                line = text[: m.start()].count("\n") + 1
                offenders.append(f"{path.relative_to(root.parent)}:{line}")
    assert not offenders, (
        "these password fields trim what is typed into them; build them with "
        f"apps.accounts.forms.password_field: {', '.join(offenders)}"
    )


def test_the_emailed_invitation_link_proves_the_mailbox_and_the_copied_one_does_not():
    """The link on the page can be copied and passed on; the one in the mail carries an extra
    token, so only it proves the mailbox.
    """
    from apps.accounts import addresses

    off = officer()
    fields = {
        "first_name": "Mail",
        "last_name": "Box",
        "callsign": "",
        "password1": "a-long-password-123",
        "password2": "a-long-password-123",
        "consent": "on",
    }

    copied = create_invitation(off, "copied@example.org", "student")
    Client().post(f"/me/invite/{copied.token}/", fields)
    u = User.objects.by_address("copied@example.org").get()
    row = u.addresses.get(address="copied@example.org")
    assert row.confirmed, "it still signs them in: nothing waits on mail (FR-103)"
    assert row.proof == "vouched", "but nobody has shown they read that mailbox"

    emailed = create_invitation(off, "emailed@example.org", "student")
    Client().post(f"/me/invite/{emailed.token}/?m={emailed.mail_token}", fields)
    row = (
        User.objects.by_address("emailed@example.org")
        .get()
        .addresses.get(address="emailed@example.org")
    )
    assert row.confirmed and row.proof == "mailbox"

    # A guessed or stale second token is no proof at all.
    guessed = create_invitation(off, "guessed@example.org", "student")
    Client().post(f"/me/invite/{guessed.token}/?m=not-the-token", fields)
    row = (
        User.objects.by_address("guessed@example.org")
        .get()
        .addresses.get(address="guessed@example.org")
    )
    assert row.proof == "vouched"
    assert addresses.confirmed(User.objects.by_address("guessed@example.org").get())


def test_an_error_about_the_whole_form_is_a_problem_message():
    """A wrong password is the whole form's error, drawn as the messages are; an error
    under one field stays a plain list."""
    User.objects.create_user("someone@example.org", "pw-Testing-123", groups=["member"])
    body = (
        Client()
        .post("/accounts/login/", {"login": "someone@example.org", "password": "wrong-Testing-1"})
        .content.decode()
    )
    assert re.search(r'<div class="msg error nonfield"><span class="lvl">Problem:</span> \S', body)
    assert 'class="errorlist nonfield"' not in body


def test_a_room_behind_one_address_is_not_locked_out_by_a_few_typos():
    """A31: the per-address limit was 5 in 5 minutes, and allauth counts before it checks the
    password, so a meeting signing in from the campus's one address was refused after five typos,
    the right password included. It is 60 now; one account's own limit is still 10."""
    for i in range(8):
        User.objects.create_user(
            f"room{i}@example.org",
            "pw-Testing-123",
            groups=["member"],
            first_name="R",
            last_name=f"{i}",
        )
    for i in range(7):  # seven people mistype once each, from one address
        Client().post(
            "/accounts/login/",
            {"login": f"room{i}@example.org", "password": "typo-typo-typo-1"},
            HTTP_X_REAL_IP="10.8.8.8",
        )
    c = Client()
    c.post(
        "/accounts/login/",
        {"login": "room7@example.org", "password": "pw-Testing-123"},
        HTTP_X_REAL_IP="10.8.8.8",
    )
    assert "_auth_user_id" in c.session


def test_the_reset_page_takes_as_long_for_an_unknown_address_as_its_floor(settings):
    import time

    settings.PASSWORD_RESET_FLOOR_SECONDS = 0.3
    started = time.monotonic()
    r = Client().post("/accounts/password/reset/", {"email": "nobody@example.org"})
    assert r.status_code == 302 and time.monotonic() - started >= 0.3


def test_a_new_spelling_of_the_host_does_not_reset_an_accounts_sign_in_lock(settings):
    settings.ALLOWED_HOSTS = ["testserver"]
    User.objects.create_user(
        "lock@example.org", "pw-Testing-123", groups=["member"], first_name="Lo", last_name="Ck"
    )
    c = Client()
    for n in range(10):
        c.post(
            "/accounts/login/",
            {"login": "lock@example.org", "password": "not-the-password-1"},
            HTTP_X_REAL_IP=f"10.0.0.{n}",
            HTTP_HOST=f"testserver:{n}",
        )
    r = c.post(
        "/accounts/login/",
        {"login": "lock@example.org", "password": "pw-Testing-123"},
        HTTP_X_REAL_IP="10.0.0.99",
        HTTP_HOST="TESTSERVER:99",
    )
    assert "Too many failed" in r.content.decode() and "_auth_user_id" not in c.session


def test_the_lockout_notice_waits_for_the_outbox_job_rather_than_the_sign_in():
    from apps.comms.models import Outbox

    owner = User.objects.create_user(
        "slow@example.org", "pw-Testing-123", groups=["member"], first_name="Sl", last_name="Ow"
    )
    c = Client()
    for n in range(11):
        c.post(
            "/accounts/login/",
            {"login": "slow@example.org", "password": "not-the-password-1"},
            HTTP_X_REAL_IP=f"10.1.0.{n}",
        )
    assert Outbox.objects.get(user=owner, category="security").state == Outbox.State.QUEUED


def test_the_clubs_short_name_is_escaped_beside_the_reset_link(settings):
    from django.core import mail

    from apps.ops.config import set_setting

    set_setting(None, "club.short_name", "Club<img src='https://attacker.example/c?")
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    u = User.objects.create_user("who@example.org", "pw-Testing-123", first_name="W", last_name="H")
    u.groups.set(Group.objects.filter(name="member"))
    Client().post("/accounts/password/reset/", {"email": "who@example.org"})
    html = [c for c, t in mail.outbox[0].alternatives if t == "text/html"][0]
    assert "<img src=" not in html and "Club&lt;img" in html
    assert "Reset my password</span></font></a>" in html, "the button is still drawn"


def _guardian_accepts(minor_email):
    inv = create_invitation(
        officer(), "kid@example.org", "student", is_minor=True, guardian_email="parent@example.org"
    )
    r = Client().post(
        f"/me/invite/{inv.token}/",
        {
            "guardian_first_name": "Pat",
            "guardian_last_name": "Parent",
            "guardian_phone": "555-0100",
            "relationship": "parent",
            "guardian_password1": "pw-Testing-123!",
            "guardian_password2": "pw-Testing-123!",
            "first_name": "Kim",
            "last_name": "Kid",
            "minor_email": minor_email,
            "password1": "pw-Kid-Testing-123!",
            "password2": "pw-Kid-Testing-123!",
            "consent": "on",
        },
    )
    assert r.status_code == 302
    return User.objects.get(first_name="Kim")


def test_an_address_the_guardian_types_for_a_minor_is_proved_before_it_signs_in():
    """The officer typed the invitation's address; one the guardian types instead is nobody's
    word yet. Stored as confirmed, a typo would hand a stranger the minor's password reset."""
    from apps.accounts import addresses
    from apps.comms.models import Outbox

    minor = _guardian_accepts("kid.typo@example.org")
    assert not minor.addresses.get().confirmed
    assert minor.addresses.get().address == "kid.typo@example.org"
    assert not addresses.sign_in_addresses(minor)
    sent = [m for m in Outbox.objects.filter(user=minor) if "/verify-address/" in m.body_html]
    assert len(sent) == 1 and "kid.typo@example.org" in sent[0].to_addresses


def test_the_invitations_own_address_for_a_minor_stays_vouched_for():
    from apps.accounts import addresses

    assert addresses.sign_in_addresses(_guardian_accepts("kid@example.org")) == {"kid@example.org"}
