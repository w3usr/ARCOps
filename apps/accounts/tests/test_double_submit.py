"""A submit made twice must not make two accounts.

The second call stands in for the double click: it is made with what the first call saw, after
the first call has finished, which is what two simultaneous submits do at the database.
"""

from datetime import timedelta

import pytest
from django.core.management import call_command
from django.test import Client
from django.utils import timezone

from apps.accounts import entry, services
from apps.accounts.models import Invitation, User
from apps.accounts.services import InvitationUsed
from apps.comms.models import Outbox

pytestmark = pytest.mark.django_db
PASSWORD = "a-Long-Password-77!"


@pytest.fixture(autouse=True)
def club():
    call_command("club_import")


def _officer():
    return User.objects.create_user(
        "off@example.org", PASSWORD, groups=["officer"], first_name="Ann", last_name="Officer"
    )


def _link(**kw):
    return entry.create_link(
        _officer(),
        label="TEST 101",
        kind=kw.pop("kind", "community"),
        expires_at=timezone.now() + timedelta(days=30),
        **kw,
    )


def _join(link, email="new@example.org"):
    return entry.join_through_link(
        link,
        email=email,
        password=PASSWORD,
        category="student",
        base_url="https://club.example",
        first_name="Kay",
        last_name="Craigie",
    )


def test_a_second_join_with_the_same_address_makes_no_second_account():
    link = _link()
    assert _join(link) is not None
    assert _join(link) is None
    assert User.objects.by_address("new@example.org").count() == 1


def test_a_second_join_past_the_cap_makes_no_account():
    link = _link(cap=1)
    assert _join(link, "one@example.org") is not None
    assert _join(link, "two@example.org") is None  # the link in hand was open when it was read
    assert not User.objects.by_address("two@example.org").exists()


def test_the_join_form_answers_a_beaten_submit_as_for_any_taken_address(monkeypatch):
    link = _link()
    real = entry.join_through_link

    def first_submit_lands_first(*args, **kwargs):
        real(*args, **kwargs)
        return real(*args, **kwargs)

    monkeypatch.setattr(entry, "join_through_link", first_submit_lands_first)
    form = {
        "email": "new@example.org",
        "first_name": "Kay",
        "middle_name": "",
        "last_name": "Craigie",
        "preferred_name": "",
        "callsign": "",
        "cell_phone": "",
        "password1": PASSWORD,
        "password2": PASSWORD,
        "consent": "on",
    }
    r = Client().post(f"/join/{link.token}/form/", form)
    assert r.status_code == 200 and "Check your email" in r.content.decode()
    assert User.objects.by_address("new@example.org").count() == 1
    # Told by the message the first submit sent; a community join never confirmed hears nothing more.
    assert Outbox.objects.filter(subject__startswith="Confirm your address").count() == 1


def test_a_minor_invitation_without_an_address_admits_one_minor_for_two_submits():
    inv = Invitation.objects.create(
        email="",
        guardian_email="guardian@example.org",
        is_minor=True,
        category="student",
        issued_by=_officer(),
        expires_at=timezone.now() + timedelta(days=14),
    )
    seen_by_each_request = [Invitation.objects.get(pk=inv.pk), Invitation.objects.get(pk=inv.pk)]
    before = User.objects.count()

    services.admit_from_invitation(seen_by_each_request[0], PASSWORD, email="", first_name="Kit")
    with pytest.raises(InvitationUsed):
        services.admit_from_invitation(
            seen_by_each_request[1], PASSWORD, email="", first_name="Kit"
        )

    assert User.objects.count() == before + 1
    assert User.objects.filter(under_18=True).count() == 1


def test_an_invitation_completed_a_moment_earlier_answers_as_used(monkeypatch):
    inv = Invitation.objects.create(
        email="new@example.org",
        category="student",
        issued_by=_officer(),
        expires_at=timezone.now() + timedelta(days=14),
    )

    def beaten(*args, **kwargs):
        raise InvitationUsed

    monkeypatch.setattr("apps.accounts.views.admit_from_invitation", beaten)
    form = {
        "first_name": "Kay",
        "middle_name": "",
        "last_name": "Craigie",
        "preferred_name": "",
        "callsign": "",
        "cell_phone": "",
        "password1": PASSWORD,
        "password2": PASSWORD,
        "consent": "on",
    }
    r = Client().post(f"/me/invite/{inv.token}/", form)
    assert r.status_code == 410
    assert not User.objects.by_address("new@example.org").exists()
