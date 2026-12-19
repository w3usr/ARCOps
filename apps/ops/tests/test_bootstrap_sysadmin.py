"""The command that makes the first account, run at the server console before anyone can sign in."""

import pytest
from django.core.management import call_command
from django.test import Client

from apps.accounts.models import User

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def club():
    call_command("club_import")


def _run(**kw):
    call_command(
        "bootstrap_sysadmin",
        **{"email": "first@example.org", "first": "First", "last": "Sysadmin", **kw},
    )
    return User.objects.by_address("first@example.org").get()


def test_the_first_sysadmin_can_sign_in_with_the_address_it_was_given(capsys):
    user = _run()
    password = capsys.readouterr().out.rsplit(": ", 1)[-1].strip()
    assert user.is_superuser and user.is_superuser
    row = user.addresses.get(address="first@example.org")
    assert row.confirmed, "whoever runs this at the console vouches for the address"
    c = Client()
    assert c.login(email="first@example.org", password=password)
    # and it lands on the forced password change, because the password is temporary (FR-7)
    assert c.get("/events/")["Location"].startswith("/accounts/password/set/")


def test_running_it_again_promotes_the_same_account_rather_than_making_a_second():
    first = _run()
    again = _run(first="Other", last="Name")
    assert again.pk == first.pk and User.objects.count() == 1
    assert again.first_name == "First", "an existing account keeps its own details"


def test_an_address_somebody_merely_typed_promotes_nobody_and_blocks_nothing(capsys):
    """A member who added the future sysadmin's address without proving it is not the account
    the console promotes, and cannot stop the console making the sysadmin either: a new account
    holds the address confirmed, and the member's unproved copy is left where it was."""
    from apps.accounts import addresses

    squatter = User.objects.create_user(
        "member@example.org", "pw-Testing-123", groups=["member"], first_name="Sam"
    )
    addresses.add(squatter, "first@example.org", confirmed=False)
    call_command("bootstrap_sysadmin", email="first@example.org", first="First", last="Sysadmin")
    squatter.refresh_from_db()
    assert not squatter.is_superuser
    admin = User.objects.by_address("first@example.org", confirmed_only=True).get()
    assert admin.pk != squatter.pk and admin.is_superuser


def test_a_member_under_18_is_never_made_a_sysadmin():
    """A mistyped address that names a minor's account stops the command (a member under 18 is
    never a sysadmin)."""
    from django.core.management.base import CommandError

    minor = User.objects.create_user(
        "first@example.org", "pw-Testing-123", groups=["member"], first_name="Kid", under_18=True
    )
    with pytest.raises(CommandError):
        call_command(
            "bootstrap_sysadmin", email="first@example.org", first="First", last="Sysadmin"
        )
    minor.refresh_from_db()
    assert not minor.is_superuser
