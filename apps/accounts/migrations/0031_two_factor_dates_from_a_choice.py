from django.db import migrations
from django.db.models import Q


def clear(apps, schema_editor):
    """Turning two-step verification on used to date the account, and that date became the start
    of the grace period once the club required the step, so a member who chose it long ago was
    stopped at once. Only a grace period actually running keeps its date: the account's level is
    required and nothing is enrolled. The rule is `apps.accounts.mfa.is_required` and
    `has_factor`, which the historical models cannot call."""
    User = apps.get_model("accounts", "User")
    ClubSetting = apps.get_model("ops", "ClubSetting")
    Authenticator = apps.get_model("mfa", "Authenticator")
    row = ClubSetting.objects.filter(key="security.two_factor_required_groups").first()
    value = row.value if row and isinstance(row.value, list) else []
    wanted = {str(key).strip() for key in value if str(key).strip()}
    required = Q(groups__name__in=wanted)
    if "sysadmin" in wanted:  # a flag, not a group
        required |= Q(is_superuser=True)
    enrolled = Authenticator.objects.filter(type__in=["totp", "webauthn"]).values("user_id")
    running = (
        User.objects.filter(required).exclude(pk__in=enrolled) if wanted else User.objects.none()
    )
    User.objects.exclude(two_factor_enabled_at=None).exclude(pk__in=running.values("pk")).update(
        two_factor_enabled_at=None
    )


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0030_user_joined_with"),
        ("ops", "0001_initial"),
        ("mfa", "0003_authenticator_type_uniq"),
    ]

    operations = [
        # Nothing to undo (the dates it clears said nothing true), and nothing for a new database.
        migrations.RunPython(clear, migrations.RunPython.noop, elidable=True),
    ]
