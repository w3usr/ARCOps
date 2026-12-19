"""Three small account fixes: the two-step grace period, joining with an address someone else
holds unconfirmed, and who a return through a join link is logged as."""

import datetime as dt
import re

import pytest
from allauth.mfa.models import Authenticator
from django.core.management import call_command
from django.test import Client
from django.utils import timezone

from apps.accounts import addresses
from apps.accounts.models import EntryLink, User
from apps.accounts.services import archive_member, request_closure
from apps.comms.models import Outbox
from apps.ops.config import set_setting
from apps.ops.models import AuditLog

pytestmark = pytest.mark.django_db
PASSWORD = "a-Long-Password-77!"
NEW_PASSWORD = "an-Even-Longer-Password-99!"


@pytest.fixture(autouse=True)
def club():
    call_command("club_import")


def _user(address, groups=("member",), **extra):
    extra.setdefault("first_name", "Rae")
    extra.setdefault("last_name", "Turner")
    return User.objects.create_user(address, PASSWORD, groups=list(groups), **extra)


def _key(user):
    return Authenticator.objects.create(
        user=user, type=Authenticator.Type.WEBAUTHN, data={"name": "Test key", "credential": {}}
    )


def _link(officer, kind):
    return EntryLink.objects.create(
        label="PHYS 101",
        kind=kind,
        required_domain="example.org" if kind == EntryLink.Kind.CLASS else "",
        created_by=officer,
        expires_at=timezone.now() + dt.timedelta(days=30),
    )


def _join(link, address, client=None):
    client = client or Client()
    response = client.post(
        f"/join/{link.token}/form/",
        {
            "email": address,
            "first_name": "Joe",
            "middle_name": "",
            "last_name": "Joiner",
            "preferred_name": "",
            "callsign": "",
            "cell_phone": "",
            "category": "student",
            "password1": NEW_PASSWORD,
            "password2": NEW_PASSWORD,
            "consent": "on",
        },
    )
    return client, response


def _sent_to_enroll(client) -> bool:
    return client.get("/", follow=True).request["PATH_INFO"] == "/accounts/2fa/"


# Two-step grace period


def test_turning_it_on_long_ago_does_not_use_up_a_later_grace_period(monkeypatch):
    """Switching it on by choice is not the requirement meeting the account: a member who did so
    long ago, then lost their only key, is told first when the club starts to require it."""
    member = _user("mem@example.org")
    _key(member)
    client = Client()
    client.force_login(member)
    client.post("/me/two-step/", {"state": "on"})
    later = timezone.now() + dt.timedelta(days=60)
    monkeypatch.setattr(timezone, "now", lambda: later)
    Authenticator.objects.filter(user=member).delete()  # the switch stays on
    set_setting(None, "security.two_factor_required_groups", ["member"])
    set_setting(None, "security.two_factor_grace_days", 14)
    client = Client()
    client.force_login(member)
    assert not _sent_to_enroll(client), "told, not stopped, on the first day"


def test_a_requirement_lifted_and_made_again_gives_a_fresh_grace_period():
    member = _user("mem@example.org")
    client = Client()
    client.force_login(member)
    set_setting(None, "security.two_factor_required_groups", ["member"])
    set_setting(None, "security.two_factor_grace_days", 14)
    client.get("/")  # told: the countdown starts
    User.objects.filter(pk=member.pk).update(
        two_factor_enabled_at=timezone.now() - dt.timedelta(days=60)
    )
    set_setting(None, "security.two_factor_required_groups", [])
    client.get("/")  # not required any more
    set_setting(None, "security.two_factor_required_groups", ["member"])
    assert not _sent_to_enroll(client), "told again before being stopped"


# Joining with an address another account holds unconfirmed


@pytest.mark.parametrize("kind", [EntryLink.Kind.CLASS, EntryLink.Kind.COMMUNITY])
def test_a_community_join_never_confirmed_does_not_hold_the_address(kind):
    """Such an account exists only once its address is confirmed: until then, someone who typed
    another person's address into a community link must not keep its owner out."""
    officer = _user("off@example.org", ["officer"], first_name="Ann", last_name="Officer")
    _join(_link(officer, EntryLink.Kind.COMMUNITY), "joe@example.org")
    squat = User.objects.by_address("joe@example.org").get()
    assert not squat.is_active
    _join(_link(officer, kind), "joe@example.org")
    joiner = User.objects.by_address("joe@example.org").exclude(pk=squat.pk).get()
    assert joiner.addresses.filter(address="joe@example.org", confirmed=False).exists()
    assert (
        not Outbox.objects.filter(user=squat, subject__icontains="account")
        .exclude(subject__icontains="confirm")
        .exists()
    ), "the unconfirmed joiner is not told its address was used"


@pytest.mark.parametrize("kind", [EntryLink.Kind.CLASS, EntryLink.Kind.COMMUNITY])
def test_a_members_address_waiting_for_confirmation_stops_a_join(kind):
    """A member who added it and has the confirmation link on its way keeps it: a joiner with
    it would hold sign-in to it and the member's link would then be refused."""
    officer = _user("off@example.org", ["officer"], first_name="Ann", last_name="Officer")
    other = _user("other@example.org", first_name="Olly", last_name="Other")
    addresses.add(other, "joe@example.org", actor=other)
    _join(_link(officer, kind), "joe@example.org")
    assert list(User.objects.by_address("joe@example.org")) == [other]


@pytest.mark.parametrize("kind", [EntryLink.Kind.CLASS, EntryLink.Kind.COMMUNITY])
def test_a_suspended_account_never_confirmed_still_stops_a_join(kind):
    """A class joiner suspended before confirming does not come back through another link."""
    officer = _user("off@example.org", ["officer"], first_name="Ann", last_name="Officer")
    _join(_link(officer, EntryLink.Kind.CLASS), "joe@example.org")
    first = User.objects.by_address("joe@example.org").get()
    User.objects.filter(pk=first.pk).update(suspended_at=timezone.now(), is_active=False)
    _join(_link(officer, kind), "joe@example.org")
    assert list(User.objects.by_address("joe@example.org")) == [first]


def test_someone_else_on_the_same_community_link_does_not_keep_the_owner_out():
    """Neither join is an account until its address is confirmed, so the second gets its own
    link, and whichever mailbox link is opened first takes the address (FR-121)."""
    from apps.accounts import entry

    officer = _user("off@example.org", ["officer"], first_name="Ann", last_name="Officer")
    link = _link(officer, EntryLink.Kind.COMMUNITY)
    squat = entry.join_through_link(
        link,
        email="joe@example.org",
        password=PASSWORD,
        category="student",
        base_url="https://club.example",
        first_name="Sam",
        last_name="Squatter",
    )
    _join(link, "joe@example.org")
    owner = User.objects.by_address("joe@example.org").exclude(pk=squat.pk).get()
    assert Outbox.objects.filter(user=owner, subject__startswith="Confirm your address").exists()
    page = Client().get(f"/verify/{entry.verification_token(owner)}/")
    assert page.context["outcome"] == "provisional"
    page = Client().get(f"/verify/{entry.verification_token(squat)}/")
    assert page.context["outcome"] == "taken"
    squat.refresh_from_db()
    assert not squat.is_active


def test_an_address_that_signs_another_joiner_in_is_still_refused_quietly():
    """A class link's window lets its joiner sign in with the address unproved, so a second
    joiner with it is answered as for any taken address, never with an error page."""
    officer = _user("off@example.org", ["officer"], first_name="Ann", last_name="Officer")
    _join(_link(officer, EntryLink.Kind.CLASS), "joe@example.org")
    _, response = _join(_link(officer, EntryLink.Kind.CLASS), "joe@example.org")  # another link
    assert response.status_code == 200 and "Check your email" in response.content.decode()
    assert User.objects.by_address("joe@example.org").count() == 1


# A return through a join link


def test_a_return_through_a_link_is_logged_as_the_member_who_came_back():
    officer = _user("off@example.org", ["officer"], first_name="Ann", last_name="Officer")
    advisor = _user("adv@example.org", ["advisor"], first_name="Ada", last_name="Visor")
    member = _user("rae@example.org")
    request_closure(member)
    archive_member(advisor, member, "graduated")
    before = AuditLog.objects.count()
    _join(_link(officer, EntryLink.Kind.CLASS), "rae@example.org")
    body = Outbox.objects.filter(user=member, subject__icontains="come back").get().body_html
    path = re.search(r'/join/return/[^"<\s]+/', body)[0]
    Client().post(path, {"new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD})
    rows = AuditLog.objects.order_by("pk")[before:]
    assert {r.action for r in rows} >= {"member.returned", "account.returned_via_link"}
    assert all(r.actor_id == member.pk for r in rows), [(r.action, r.actor_label) for r in rows]
