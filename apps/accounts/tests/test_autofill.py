"""Where people type their own details, each field says what it is, so the browser can fill it in
(WCAG 1.3.5, Identify Input Purpose). Every form that posts refuses restored values
(autocomplete="off"), and a field's own purpose outranks its form's, so this is what keeps
autofill working for a person's own name, number and new password. Someone else's details,
an officer's view of a member or a guardian applying for a minor, are never offered the
typist's own."""

import re
from datetime import timedelta

import pytest
from django.core.management import call_command
from django.test import Client
from django.utils import timezone

from apps.accounts.models import EntryLink, Invitation, User

pytestmark = pytest.mark.django_db

OWN = {
    "first_name": "given-name",
    "middle_name": "additional-name",
    "last_name": "family-name",
    "preferred_name": "nickname",
    "cell_phone": "tel",
    "password1": "new-password",
    "password2": "new-password",
}


@pytest.fixture(autouse=True)
def club():
    call_command("club_import")


@pytest.fixture
def officer():
    return User.objects.create_user(
        "off@example.org", "pw-Testing-123", groups=["officer"], first_name="A", last_name="B"
    )


def _purposes(body: str) -> dict:
    out = {}
    for tag in re.findall(r"<input\b[^>]*>", body):
        name = re.search(r'name="([^"]+)"', tag)
        if name:
            purpose = re.search(r'autocomplete="([^"]+)"', tag)
            out[name.group(1)] = purpose.group(1) if purpose else None
    return out


def test_joining_through_a_link_names_each_of_your_own_fields(officer):
    link = EntryLink.objects.create(
        label="Physics 101",
        kind=EntryLink.Kind.CLASS,
        created_by=officer,
        expires_at=timezone.now() + timedelta(days=7),
    )
    got = _purposes(Client().get(f"/join/{link.token}/", follow=True).content.decode())
    assert {k: got.get(k) for k in [*OWN, "email"]} == {**OWN, "email": "email"}


def test_accepting_an_invitation_names_each_of_your_own_fields(officer):
    inv = Invitation.objects.create(
        email="new@example.org",
        category="student",
        issued_by=officer,
        expires_at=timezone.now() + timedelta(days=14),
    )
    got = _purposes(Client().get(f"/me/invite/{inv.token}/", follow=True).content.decode())
    assert {k: got.get(k) for k in OWN} == OWN


def test_a_guardian_is_offered_their_own_details_never_for_the_minors(officer):
    inv = Invitation.objects.create(
        email="kid@example.org",
        category="student",
        issued_by=officer,
        is_minor=True,
        guardian_email="parent@example.org",
        expires_at=timezone.now() + timedelta(days=14),
    )
    got = _purposes(Client().get(f"/me/invite/{inv.token}/", follow=True).content.decode())
    assert got["guardian_first_name"] == "given-name"
    assert got["guardian_last_name"] == "family-name"
    assert got["guardian_phone"] == "tel"
    assert got["first_name"] is None and got["last_name"] is None


def test_your_own_account_names_your_fields_and_someone_elses_does_not():
    member = User.objects.create_user(
        "m@example.org", "pw-Testing-123", groups=["member"], first_name="Mo", last_name="M"
    )
    c = Client()
    c.force_login(member)
    own = _purposes(c.get(f"/members/{member.pk}/edit/").content.decode())
    assert own["preferred_name"] == "nickname" and own["cell_phone"] == "tel"
    # A sysadmin edits every field of anyone's account, and is offered none of their own.
    sysadmin = User.objects.create_user("sa@example.org", "pw-Testing-123", is_superuser=True)
    c.force_login(sysadmin)
    session = c.session
    session["acting_view"] = "sysadmin"
    session.save()
    theirs = _purposes(c.get(f"/members/{member.pk}/edit/").content.decode())
    assert "first_name" in theirs and "cell_phone" in theirs
    assert theirs["first_name"] is None and theirs["cell_phone"] is None
