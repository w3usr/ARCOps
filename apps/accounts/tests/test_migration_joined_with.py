"""The migration that records the address a class link was joined with: it takes out of the
sign-in library's table every address the new rule no longer lets sign in."""

from datetime import timedelta

import pytest
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.utils import timezone

pytestmark = pytest.mark.django_db(transaction=True)
BEFORE, AFTER = [("accounts", "0029_user_on_leaderboard")], [("accounts", "0030_user_joined_with")]


@pytest.fixture(autouse=True)
def _back_to_the_latest():
    """Each test migrates backwards; the tests after it need today's tables."""
    yield
    ex = MigrationExecutor(connection)
    ex.migrate(ex.loader.graph.leaf_nodes())


def test_addresses_added_inside_a_window_stop_signing_in():
    ex = MigrationExecutor(connection)
    ex.migrate(BEFORE)
    old = ex.loader.project_state(BEFORE).apps
    User, Address = old.get_model("accounts", "User"), old.get_model("accounts", "Address")
    EmailAddress = old.get_model("account", "EmailAddress")
    kid = User.objects.create(verification_deadline=timezone.now() + timedelta(days=3))
    for address in ("kid@uni.example", "other@uni.example"):
        Address.objects.create(user=kid, address=address)
        EmailAddress.objects.create(user=kid, email=address, verified=True)
    # took the joined address off, kept a later one
    left = User.objects.create(verification_deadline=timezone.now() + timedelta(days=3))
    Address.objects.create(user=left, address="later@uni.example")
    Address.objects.filter(user=left).update(created=timezone.now() + timedelta(hours=1))
    EmailAddress.objects.create(user=left, email="later@uni.example", verified=True)

    ex = MigrationExecutor(connection)
    ex.migrate(AFTER)
    new = ex.loader.project_state(AFTER).apps
    User, EmailAddress = new.get_model("accounts", "User"), new.get_model("account", "EmailAddress")
    assert User.objects.get(pk=kid.pk).joined_with == "kid@uni.example"
    assert set(EmailAddress.objects.values_list("email", flat=True)) == {"kid@uni.example"}
    assert User.objects.get(pk=left.pk).joined_with == ""
