"""A member's addresses: which of them sign them in, how one is proved, and what keeps an
account reachable.

So an account is its `public_id`; every confirmed address signs its owner in; an unconfirmed one
receives club mail and signs nobody in; and the last address stays.
"""

import re

import pytest
from allauth.account.models import EmailAddress
from django.core import mail
from django.test import Client

from apps.accounts import addresses
from apps.accounts.models import User
from apps.ops.models import AuditLog

pytestmark = pytest.mark.django_db
PASSWORD = "pw-Testing-123"


def _member(email="mem@example.edu", **kw):
    kw.setdefault("first_name", "Mem")
    kw.setdefault("last_name", "Ber")
    kw.setdefault("groups", ["member"])
    return User.objects.create_user(email, PASSWORD, **kw)


def test_every_confirmed_address_signs_you_in_and_an_unconfirmed_one_does_not():
    u = _member()
    addresses.add(u, "mem.home@example.org")
    c = Client()
    assert c.login(email="mem@example.edu", password=PASSWORD)
    c.logout()
    assert not c.login(email="mem.home@example.org", password=PASSWORD)

    addresses.mark_confirmed(u, "mem.home@example.org")
    assert c.login(email="mem.home@example.org", password=PASSWORD)
    assert c.login(email="MEM.HOME@example.org", password=PASSWORD)  # case is not a barrier


def test_the_account_is_its_key_so_its_addresses_can_all_change():
    """Nothing identifies the account but `public_id`, which is why a member may replace the
    address they joined with and still be the same person to every record."""
    u = _member()
    key = u.public_id
    addresses.add(u, "mem.new@example.edu", confirmed=True)
    addresses.remove(u, "mem@example.edu", actor=u)
    u.refresh_from_db()
    assert u.public_id == key and u.email == "mem.new@example.edu"
    assert Client().login(email="mem.new@example.edu", password=PASSWORD)


def _confirm_it_is_them(c, user):
    """Adding or taking off one's own address asks for Confirm Access first."""
    r = c.post(f"/members/{user.pk}/edit/", {"action": "address_add", "address": ""})
    assert "/accounts/reauthenticate/" in r["Location"]
    c.post("/accounts/reauthenticate/", {"password": PASSWORD, "next": f"/members/{user.pk}/edit/"})


def test_a_session_alone_cannot_add_or_remove_its_own_addresses():
    m = _member()
    addresses.add(m, "mem.home@example.org", actor=m)
    c = Client()
    c.force_login(m)
    for action, address in (
        ("address_add", "thief@example.org"),
        ("address_remove", "mem.home@example.org"),
    ):
        r = c.post(f"/members/{m.pk}/edit/", {"action": action, "address": address})
        assert "/accounts/reauthenticate/" in r["Location"], action
    assert {a.address for a in addresses.on_file(m)} == {"mem@example.edu", "mem.home@example.org"}


def test_a_member_adds_an_address_and_confirms_it_from_the_link_sent_to_it(settings):
    from apps.ops.config import set_setting

    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    set_setting(None, "defaults.email_delivery", "on")
    u = _member()
    c = Client()
    c.force_login(u)
    _confirm_it_is_them(c, u)
    r = c.post(
        f"/members/{u.pk}/edit/",
        {"action": "address_add", "address": "mem.home@example.org"},
        follow=True,
    )
    assert r.status_code == 200
    assert {a.address for a in addresses.on_file(u)} == {
        "mem@example.edu",
        "mem.home@example.org",
    }
    sent = [m for m in mail.outbox if m.to == ["mem.home@example.org"]]
    assert sent, "a confirmation link goes to the address itself"
    assert "/verify-address/" in sent[-1].body  # the text part carries a link that survives copying
    html = [c for c, t in sent[-1].alternatives if t == "text/html"][0]
    # The one thing the mail asks for is a button, so read the href rather than the text beside it
    link = re.search(r'href="(http[^"]*/verify-address/[^"]*)"', html).group(1)
    assert addresses.confirmed(u) == {"mem@example.edu"}

    r = Client().get(link)
    assert r.status_code == 200 and b"Address confirmed" in r.content
    assert "mem.home@example.org" in addresses.confirmed(u)
    assert AuditLog.objects.filter(action="address.confirmed").exists()


def test_a_vouched_address_can_be_proved_from_its_own_mailbox(settings):
    """An address vouched for when the account was made is confirmed but not proved, so the
    station and computer agreements refuse it, and the profile offers Prove it is yours. That
    button used to answer "already confirmed" and send nothing, so it could never be proved."""
    from apps.accounts.models import Address
    from apps.ops.config import set_setting

    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    set_setting(None, "defaults.email_delivery", "on")
    u = _member()  # vouched, as an account an officer made
    assert Address.objects.get(user=u).proof == Address.Proof.VOUCHED
    c = Client()
    c.force_login(u)
    assert "Prove it is yours" in c.get(f"/members/{u.pk}/edit/").content.decode()
    c.post(f"/members/{u.pk}/edit/", {"action": "address_send_link", "address": u.email})
    sent = [m for m in mail.outbox if m.to == [u.email]]
    assert sent, "the link goes to the address being proved"
    html = [c for c, t in sent[-1].alternatives if t == "text/html"][0]
    Client().get(re.search(r'href="(http[^"]*/verify-address/[^"]*)"', html).group(1))
    assert Address.objects.get(user=u).proof == Address.Proof.MAILBOX
    # once proved, the button is gone and asking again sends nothing
    assert "Prove it is yours" not in c.get(f"/members/{u.pk}/edit/").content.decode()
    before = len(mail.outbox)
    r = c.post(
        f"/members/{u.pk}/edit/",
        {"action": "address_send_link", "address": u.email},
        follow=True,
    )
    assert len(mail.outbox) == before and "already proved" in r.content.decode()


def test_an_officer_can_confirm_an_address_without_any_mail():
    """Nothing here may depend on mail arriving, so the officer's word is enough."""
    off = _member("off@example.edu", groups=["officer"])
    m = _member()
    addresses.add(m, "mem.home@example.org")
    c = Client()
    c.force_login(off)
    confirm = {"action": "address_confirm", "address": "mem.home@example.org"}
    asked = c.post(f"/members/{m.pk}/edit/", confirm)  # the officer confirms it is them first
    c.post(asked["Location"], {"password": PASSWORD})
    r = c.post(f"/members/{m.pk}/edit/", confirm, follow=True)
    assert r.status_code == 200 and b"is confirmed" in r.content
    assert "mem.home@example.org" in addresses.confirmed(m)
    assert Client().login(email="mem.home@example.org", password=PASSWORD)


def test_an_address_confirmed_on_one_account_cannot_be_claimed_by_another():
    a = _member("a@example.edu")
    b = _member("b@example.edu")
    addresses.add(a, "shared@example.org")
    addresses.add(b, "shared@example.org")
    addresses.mark_confirmed(a, "shared@example.org")
    with pytest.raises(addresses.AddressInUse):
        addresses.mark_confirmed(b, "shared@example.org")
    assert "shared@example.org" not in addresses.confirmed(b)


def test_an_address_another_account_confirmed_is_refused_as_it_is_added():
    """Refused at once, so no link meant for this account reaches the other's mailbox."""
    owner = _member("owner@example.edu")
    addresses.mark_confirmed(owner, "owner@example.edu")
    other = _member("other@example.edu")
    c = Client()
    c.force_login(other)
    _confirm_it_is_them(c, other)
    r = c.post(
        f"/members/{other.pk}/edit/",
        {"action": "address_add", "address": "owner@example.edu"},
        follow=True,
    )
    assert "Another account has already confirmed that address." in r.content.decode()
    assert "owner@example.edu" not in {a.address for a in addresses.on_file(other)}
    assert not [m for m in mail.outbox if m.to == ["owner@example.edu"]]


def test_an_account_keeps_its_last_address():
    """An account with no address has nothing to reach its owner by and no way back in but the
    one-time password an officer issues."""
    m = _member()
    with pytest.raises(addresses.LastAddress):
        addresses.remove(m, "mem@example.edu", actor=m)
    c = Client()
    c.force_login(m)
    _confirm_it_is_them(c, m)
    r = c.post(
        f"/members/{m.pk}/edit/",
        {"action": "address_remove", "address": "mem@example.edu"},
        follow=True,
    )
    assert b"keeps at least one address" in r.content
    assert addresses.on_file(m)


def test_the_only_confirmed_address_stays_while_an_unconfirmed_one_remains():
    """Removing it would leave an address that signs nobody in."""
    m = _member()
    addresses.add(m, "mem.home@example.org")
    with pytest.raises(addresses.LastAddress):
        addresses.remove(m, "mem@example.edu", actor=m)
    assert addresses.confirmed(m) == {"mem@example.edu"}
    addresses.remove(m, "mem.home@example.org", actor=m)  # the unconfirmed one may go
    assert {a.address for a in addresses.on_file(m)} == {"mem@example.edu"}


def test_an_address_taken_off_the_account_stops_signing_you_in():
    m = _member()
    addresses.add(m, "mem.home@example.org", confirmed=True)
    addresses.remove(m, "mem.home@example.org", actor=m)
    assert "mem.home@example.org" not in addresses.confirmed(m)
    assert not EmailAddress.objects.filter(user=m, email="mem.home@example.org").exists()
    assert not Client().login(email="mem.home@example.org", password=PASSWORD)


def test_club_mail_follows_the_delivery_switch_and_one_address_always_receives():
    from apps.comms.services import recipient_addresses

    m = _member()
    addresses.add(m, "mem.home@example.org", confirmed=True)
    c = Client()
    c.force_login(m)
    c.post(f"/members/{m.pk}/edit/", {"action": "address_delivery", "address": "mem@example.edu"})
    assert recipient_addresses(m) == ["mem.home@example.org"]

    r = c.post(
        f"/members/{m.pk}/edit/",
        {"action": "address_delivery", "address": "mem.home@example.org"},
        follow=True,
    )
    assert b"at least one address" in r.content
    assert [m.level_tag for m in r.context["messages"]][-1] == "warning"  # Careful:, not Problem:
    assert recipient_addresses(m) == ["mem.home@example.org"]


def test_only_a_sysadmin_takes_a_confirmation_away_and_never_the_last_one():
    sysadmin = _member("sys@example.edu", is_superuser=True)
    m = _member()
    addresses.add(m, "mem.home@example.org", confirmed=True)
    c = Client()
    c.force_login(sysadmin)
    session = c.session  # address surgery is a sysadmin's, so it needs the raised level
    session["acting_view"] = "sysadmin"
    session.save()
    c.post(
        f"/members/{m.pk}/edit/", {"action": "address_unconfirm", "address": "mem.home@example.org"}
    )
    assert addresses.confirmed(m) == {"mem@example.edu"}
    r = c.post(
        f"/members/{m.pk}/edit/",
        {"action": "address_unconfirm", "address": "mem@example.edu"},
        follow=True,
    )
    assert b"only way in" in r.content and addresses.confirmed(m) == {"mem@example.edu"}


def test_an_officer_adds_and_confirms_but_does_not_take_away():
    """An officer cannot stop an address signing a member in, or turn off their club mail; a
    member adjusts their own mail settings.

    An officer who needs to shut an account out suspends it, where the act is named and reasoned.
    """
    off = _member("off@example.edu", groups=["officer"])
    m = _member()
    addresses.add(m, "mem.home@example.org", confirmed=True)
    addresses.add(m, "mem.new@example.org")  # unconfirmed, so the officer's waiver shows
    c = Client()
    c.force_login(off)

    body = c.get(f"/members/{m.pk}/edit/").content.decode()
    assert "Confirm it myself" in body and "Send them the link" in body
    assert "Turn club mail" not in body and "Stop it signing them in" not in body
    assert "Remove this address" not in body

    for action, address in (
        ("address_unconfirm", "mem.home@example.org"),
        ("address_delivery", "mem.home@example.org"),
        ("address_remove", "mem.home@example.org"),
    ):
        c.post(f"/members/{m.pk}/edit/", {"action": action, "address": address})
        assert "mem.home@example.org" in addresses.confirmed(m), action
        assert [a for a in addresses.on_file(m) if a.address == address][0].delivery, action

    # their own, though, is their own
    own = Client()
    own.force_login(m)
    own.post(
        f"/members/{m.pk}/edit/",
        {"action": "address_delivery", "address": "mem.home@example.org"},
    )
    assert not [a for a in addresses.on_file(m) if a.address == "mem.home@example.org"][0].delivery


@pytest.mark.parametrize("level", ["officer", "advisor"])
def test_nobody_adds_or_confirms_an_address_on_an_account_at_or_above_their_level(level):
    """A confirmed address receives the password reset, so adding and confirming one on a
    sysadmin's or a peer's account was a way into it. The same bound as A24's temporary
    password: only accounts strictly below the actor's level."""
    actor = _member(f"{level}@example.edu", groups=[level])
    peer = _member(f"peer.{level}@example.edu", groups=[level])
    sysadmin = User.objects.create_user(
        "sys@example.edu", PASSWORD, first_name="Sys", last_name="Admin", is_superuser=True
    )
    c = Client()
    c.force_login(actor)
    for target in (peer, sysadmin):
        addresses.add(target, f"waiting.{target.pk}@example.org")  # unconfirmed, on file
        body = c.get(f"/members/{target.pk}/edit/").content.decode()
        assert "Confirm it myself" not in body and 'value="address_add"' not in body
        for action, address in (
            ("address_add", "attacker@example.org"),
            ("address_confirm", f"waiting.{target.pk}@example.org"),
        ):
            c.post(f"/members/{target.pk}/edit/", {"action": action, "address": address})
        on_file = {a.address for a in addresses.on_file(target)}
        assert "attacker@example.org" not in on_file, target
        assert f"waiting.{target.pk}@example.org" not in addresses.confirmed(target), target

    below = _member("below@example.edu")  # a member: still helped, as before
    c.post(f"/members/{below.pk}/edit/", {"action": "address_add", "address": "new@example.org"})
    assert "new@example.org" in {a.address for a in addresses.on_file(below)}


def test_the_librarys_own_address_pages_change_nothing():
    from allauth.account.models import EmailAddress

    m = _member()
    c = Client()
    c.force_login(m)
    r = c.post("/accounts/email/", {"action_add": "", "email": "newstudent@example.edu"})
    assert r.status_code == 302 and r["Location"] == "/me/edit/"
    assert not EmailAddress.objects.filter(email="newstudent@example.edu").exists()
    assert c.get("/accounts/confirm-email/some-key/")["Location"] == "/me/edit/"


def test_an_officers_session_alone_cannot_confirm_an_address_on_another_account():
    """A confirmed address receives the reset, so an officer's word is given in person."""
    off = _member("off@example.edu", groups=["officer"])
    m = _member()
    addresses.add(m, "thief@example.org")
    c = Client()
    c.force_login(off)
    r = c.post(
        f"/members/{m.pk}/edit/", {"action": "address_confirm", "address": "thief@example.org"}
    )
    assert "/accounts/reauthenticate/" in r["Location"]
    assert "thief@example.org" not in addresses.confirmed(m)
    r = c.post(r["Location"], {"password": PASSWORD})
    assert r["Location"] == f"/members/{m.pk}/edit/"
    c.post(f"/members/{m.pk}/edit/", {"action": "address_confirm", "address": "thief@example.org"})
    assert "thief@example.org" in addresses.confirmed(m)


def test_the_address_joined_with_stops_signing_in_when_its_window_closes():
    from datetime import timedelta

    from django.utils import timezone

    kid = _member("kid@uni.example", groups=["member"])
    kid.addresses.update(confirmed=False)
    kid.joined_with, kid.verification_deadline = (
        "kid@uni.example",
        timezone.now() + timedelta(days=1),
    )
    kid.save()
    addresses.add(kid, "kid.home@example.org", actor=kid)
    addresses.mark_confirmed(kid, "kid.home@example.org", proof="mailbox")
    User.objects.filter(pk=kid.pk).update(verification_deadline=timezone.now() - timedelta(hours=1))
    c = Client()
    c.post("/accounts/login/", {"login": "kid@uni.example", "password": PASSWORD})
    assert "_auth_user_id" not in c.session, "a window that closed vouches for nothing"
    assert not EmailAddress.objects.filter(email="kid@uni.example").exists()
    c.post("/accounts/login/", {"login": "kid.home@example.org", "password": PASSWORD})
    assert "_auth_user_id" in c.session, "the address they proved still does"
