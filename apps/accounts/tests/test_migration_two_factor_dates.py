"""The migration that clears grace-period dates which only record a choice made long ago: such a
date must not stand as the start of a grace period when the club later requires the step."""

from datetime import timedelta

import pytest
from allauth.mfa.models import Authenticator
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.utils import timezone

pytestmark = pytest.mark.django_db(transaction=True)
BEFORE = [("accounts", "0030_user_joined_with")]
AFTER = [("accounts", "0031_two_factor_dates_from_a_choice")]


def test_only_a_grace_period_still_running_keeps_its_date():
    ex = MigrationExecutor(connection)
    ex.migrate(BEFORE)
    old = ex.loader.project_state(BEFORE).apps
    User, Group = old.get_model("accounts", "User"), old.get_model("auth", "Group")
    Setting = old.get_model("ops", "ClubSetting")
    Setting.objects.update_or_create(
        key="security.two_factor_required_groups", defaults={"value": ["officer", "sysadmin"]}
    )
    officers, _ = Group.objects.get_or_create(name="officer")
    members, _ = Group.objects.get_or_create(name="member")
    long_ago = timezone.now() - timedelta(days=400)

    def account(group=None, **extra):
        u = User.objects.create(two_factor_enabled_at=long_ago, **extra)
        if group:
            u.groups.add(group)
        return u

    chose_it = account(members)  # not required: a choice, not a grace period
    counting = account(officers)  # required, nothing enrolled: still counting
    sysadmin = account(is_superuser=True)  # required by the club's sysadmin key
    enrolled = account(officers)  # required and enrolled: no grace period runs
    # The library's table is not in the historical state this migration starts from.
    Authenticator.objects.create(user_id=enrolled.pk, type="totp", data={})

    ex = MigrationExecutor(connection)
    ex.migrate(AFTER)
    User = ex.loader.project_state(AFTER).apps.get_model("accounts", "User")
    left = dict(User.objects.values_list("pk", "two_factor_enabled_at"))
    assert left[chose_it.pk] is None
    assert left[counting.pk] == long_ago
    assert left[sysadmin.pk] == long_ago
    assert left[enrolled.pk] is None


def test_nothing_required_clears_every_date():
    ex = MigrationExecutor(connection)
    ex.migrate(BEFORE)
    User = ex.loader.project_state(BEFORE).apps.get_model("accounts", "User")
    User.objects.create(two_factor_enabled_at=timezone.now())
    ex = MigrationExecutor(connection)
    ex.migrate(AFTER)
    User = ex.loader.project_state(AFTER).apps.get_model("accounts", "User")
    assert not User.objects.exclude(two_factor_enabled_at=None).exists()
