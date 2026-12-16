"""Deleting an account is a sysadmin's alone (FR-118, technical addendum A42).

The Permission levels page offered "Delete an account outright" like any other capability, so a
club could grant it to a level. A level holding it could delete its peers and the accounts above
it. The page no longer offers it and the deletion refuses anyone but a sysadmin; this takes it
off every level, and off any account it was given to directly, that already held it.

Not undone: which levels held it is not kept, and a sysadmin holds it whatever the levels say.
"""

from django.db import migrations


def take_away(apps, schema_editor):
    Permission = apps.get_model("auth", "Permission")
    for row in Permission.objects.filter(
        content_type__app_label="ops", codename="delete_accounts"
    ):
        row.group_set.clear()
        row.user_set.clear()


class Migration(migrations.Migration):
    dependencies = [
        ("ops", "0015_server_errors_counted"),
    ]
    operations = [migrations.RunPython(take_away, migrations.RunPython.noop)]
