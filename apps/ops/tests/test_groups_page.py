"""The page where a club decides what its groups may do.

Access groups (member, officer, faculty advisor, and so on) are configurable, so a sysadmin can
define new access levels on their own.
"""

import pytest
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import Client

from apps.accounts.models import User
from apps.ops.models import AuditLog

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def club():
    call_command("club_import")


def _user(email, groups=(), **kw):
    kw.setdefault("first_name", email.split("@")[0].title())
    kw.setdefault("last_name", "Tester")
    return User.objects.create_user(email, "pw-Testing-123", groups=list(groups), **kw)


def _as(user, view="sysadmin"):
    c = Client()
    c.force_login(user)
    if user.is_superuser:
        session = c.session  # the level a sysadmin's session acts at
        session["acting_view"] = view
        session.save()
    return c


def test_only_an_account_that_may_manage_groups_opens_the_page():
    sysadmin = _user("sys@example.org", is_superuser=True)
    officer = _user("off@example.org", ["officer"])
    assert _as(sysadmin).get("/ops/groups/").status_code == 200
    assert _as(officer).get("/ops/groups/").status_code == 404


def test_a_sysadmin_changes_what_a_group_may_do():
    sysadmin = _user("sys@example.org", is_superuser=True)
    officer = _user("off@example.org", ["officer"])
    assert not officer.may("view_archive")

    group = Group.objects.get(name="officer")
    held = [p.codename for p in group.permissions.all()]
    c = _as(sysadmin)
    c.post(
        "/ops/groups/",
        {
            "action": "save",
            "groups_in_form": [group.pk],
            f"caps_{group.pk}": [*held, "view_archive"],
        },
    )

    officer = User.objects.get(pk=officer.pk)  # permissions are cached on the instance
    assert officer.may("view_archive")
    assert _as(officer).get("/members/archive/", follow=True).status_code == 200
    assert AuditLog.objects.filter(action="group.capabilities_changed").exists()


def test_deleting_accounts_is_never_granted_to_a_level():
    """Sysadmins only: the page does not offer it, and a posted box for it is ignored."""
    from apps.accounts.services import DeletionRefused, delete_account

    sysadmin = _user("sys@example.org", is_superuser=True)
    group = Group.objects.get(name="advisor")
    held = [p.codename for p in group.permissions.all()]
    c = _as(sysadmin)
    assert 'value="delete_accounts"' not in c.get("/ops/groups/").content.decode()
    c.post(
        "/ops/groups/",
        {
            "action": "save",
            "groups_in_form": [group.pk],
            f"caps_{group.pk}": [*held, "delete_accounts"],
        },
    )
    advisor = _user("adv@example.org", ["advisor"])
    assert not advisor.may("delete_accounts")
    # and the service refuses anyone but a sysadmin at the top level, whatever they hold
    member = _user("m@example.org", ["member"])
    with pytest.raises(DeletionRefused):
        delete_account(advisor, member, "testing")
    with pytest.raises(DeletionRefused):
        delete_account(sysadmin, sysadmin, "testing")
    _user("sys2@example.org", is_superuser=True)  # so sysadmin is not the last one
    with pytest.raises(DeletionRefused):
        delete_account(sysadmin, sysadmin, "testing")
    delete_account(sysadmin, member, "testing")
    assert not User.objects.get(pk=member.pk).is_active


def test_the_migration_takes_deleting_accounts_off_every_level_that_held_it():
    from importlib import import_module

    from django.apps import apps
    from django.contrib.auth.models import Permission

    migration = import_module("apps.ops.migrations.0016_deleting_accounts_is_sysadmin_only")
    row = Permission.objects.get(content_type__app_label="ops", codename="delete_accounts")
    group = Group.objects.get(name="advisor")
    group.permissions.add(row)
    given = _user("given@example.org", ["member"])
    given.user_permissions.add(row)
    migration.take_away(apps, None)
    assert not group.permissions.filter(pk=row.pk).exists()
    assert not User.objects.get(pk=given.pk).may("delete_accounts")


def test_a_club_invents_a_group_of_its_own():
    sysadmin = _user("sys@example.org", is_superuser=True)
    c = _as(sysadmin)
    c.post("/ops/groups/", {"action": "new", "name": "Station Manager"})
    made = Group.objects.get(name="station_manager")

    c.post(
        "/ops/groups/",
        {
            "action": "save",
            "groups_in_form": [made.pk],
            f"caps_{made.pk}": ["manage_events", "view_reports"],
        },
    )
    keeper = _user("keep@example.org", ["station_manager"])
    assert keeper.may("manage_events") and not keeper.may("approve_agreements")
    assert AuditLog.objects.filter(action="group.created").exists()


def test_a_group_with_members_is_not_deleted_and_an_empty_one_is():
    sysadmin = _user("sys@example.org", is_superuser=True)
    _user("off@example.org", ["officer"])
    c = _as(sysadmin)
    officers = Group.objects.get(name="officer")
    r = c.post("/ops/groups/", {"action": "delete", "group": officers.pk}, follow=True)
    assert b"still has members" in r.content and Group.objects.filter(pk=officers.pk).exists()

    spare = Group.objects.create(name="spare")
    c.post("/ops/groups/", {"action": "delete", "group": spare.pk})
    assert not Group.objects.filter(name="spare").exists()


def test_nobody_can_save_away_the_last_account_that_decides_who_may_do_what():
    """The one edit that cannot be undone from inside the application."""
    sysadmin = _user("sys@example.org", is_superuser=True)
    advisor_group = Group.objects.get(name="advisor")
    c = _as(sysadmin)
    # stripping every group changes nothing about a sysadmin, who is not in one
    c.post(
        "/ops/groups/",
        {"action": "save", "groups_in_form": [advisor_group.pk]},
    )
    sysadmin = User.objects.get(pk=sysadmin.pk)
    assert sysadmin.may("assign_groups") and sysadmin.may("manage_groups")
    assert not Group.objects.get(name="advisor").permissions.exists()


def test_this_page_is_the_only_place_a_level_changes():
    """Django's Group admin wrote no audit row, so the next import undid its edits (TR-42, A6)."""
    from django.contrib import admin

    assert not admin.site.is_registered(Group)


def test_a_level_without_a_configured_sentence_is_described_in_one_that_starts_capitalised():
    from apps.ops.groups import summary_of

    assert summary_of("treasurer", [], ["view_directory"])[0].isupper()
    assert summary_of("treasurer", [], ["view_directory", "view_reports"])[0].isupper()
