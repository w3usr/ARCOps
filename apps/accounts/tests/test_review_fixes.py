"""Second review round: a minor's unapproved address, and entry links racing a revoke."""

from datetime import timedelta
from unittest import mock

import pytest
from django.test import Client
from django.utils import timezone

from apps.accounts import entry
from apps.accounts.models import Address, EntryLink, Guardianship, User
from apps.comms.services import recipient_addresses

pytestmark = pytest.mark.django_db


def _user(email, level="member", **kw):
    kw.setdefault("first_name", email.split("@")[0].title())
    kw.setdefault("last_name", "Tester")
    kw.setdefault("category", "student")
    return User.objects.create_user(
        email,
        "pw-Testing-123",
        groups=[] if level == "sysadmin" else [level],
        is_superuser=level == "sysadmin",
        **kw,
    )


def _as(user, view="sysadmin"):
    c = Client()
    c.force_login(user)
    if user.is_superuser:
        session = c.session  # the level a sysadmin's session acts at
        session["acting_view"] = view
        session.save()
    return c


def _minor_with_unapproved_address():
    """A minor with a guardian, and an address an officer added that no guardian approved."""
    officer = _user("off@example.org", "officer")
    guardian = _user("parent@example.org", category="community")
    minor = _user("kid@example.org", under_18=True)
    Guardianship.objects.create(minor=minor, guardian=guardian, relationship="parent")
    _as(officer).post(
        f"/members/{minor.pk}/edit/", {"action": "address_add", "address": "kid.new@example.org"}
    )
    row = Address.objects.get(user=minor, address="kid.new@example.org")
    assert not row.confirmed and not row.delivery
    return minor


def test_an_unapproved_address_on_a_minors_account_gets_no_mail_when_nothing_has_mail_on():
    """With no address switched on, mail falls back to every address; on a minor's account that
    must not include one the guardians have not approved. The guardians still receive it."""
    minor = _minor_with_unapproved_address()
    Address.objects.filter(user=minor, address="kid@example.org").update(delivery=False)
    to = recipient_addresses(minor)
    assert "kid.new@example.org" not in to
    assert "parent@example.org" in to and "kid@example.org" in to


def test_club_mail_cannot_be_turned_on_for_an_address_the_guardians_have_not_approved():
    minor = _minor_with_unapproved_address()
    admin = _as(_user("root@example.org", "sysadmin"))
    page = f"/members/{minor.pk}/edit/"
    assert "Turn club mail on" not in admin.get(page).content.decode()
    r = admin.post(
        page, {"action": "address_delivery", "address": "kid.new@example.org"}, follow=True
    )
    assert "A guardian approves" in r.content.decode()
    assert not Address.objects.get(user=minor, address="kid.new@example.org").delivery
    assert "kid.new@example.org" not in recipient_addresses(minor)


@pytest.mark.parametrize("action", ["resume", "pause", "extend"])
def test_an_action_that_loaded_the_link_before_a_revoke_does_not_undo_it(action):
    """Two officers at once: one revokes while the other's resume, pause or extension has already
    read the link. The revoke stands."""
    officer = _user("off@example.org", "officer")
    link = entry.create_link(
        officer, label="Race", kind="community", expires_at=timezone.now() + timedelta(days=30)
    )
    link.state = EntryLink.State.PAUSED
    link.save()
    stale = EntryLink.objects.get(pk=link.pk)  # what the slower request read
    EntryLink.objects.filter(pk=link.pk).update(state=EntryLink.State.REVOKED)
    expires = stale.expires_at
    with mock.patch("apps.accounts.views_entry.get_object_or_404", return_value=stale):
        r = _as(officer).post(f"/me/entry-links/{link.pk}/", {"action": action}, follow=True)
    link.refresh_from_db()
    assert link.state == EntryLink.State.REVOKED and link.expires_at == expires
    assert "is revoked; make a new link" in r.content.decode()


def test_extend_and_revoke_still_work():
    officer = _user("off@example.org", "officer")
    link = entry.create_link(
        officer, label="Live", kind="community", expires_at=timezone.now() + timedelta(days=1)
    )
    c = _as(officer)
    c.post(f"/me/entry-links/{link.pk}/", {"action": "extend"})
    link.refresh_from_db()
    assert link.expires_at > timezone.now() + timedelta(days=30)
    c.post(f"/me/entry-links/{link.pk}/", {"action": "revoke"})
    link.refresh_from_db()
    assert link.state == EntryLink.State.REVOKED
