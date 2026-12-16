from datetime import timedelta

from django.db import migrations, models
from django.utils import timezone


def backfill(apps, schema_editor):
    """For accounts that came through a class link: record the address they joined with, then
    take every sign-in row the new rule no longer allows out of the library's table, as
    `apps.accounts.addresses.mirror` would (the historical models cannot call it)."""
    User = apps.get_model("accounts", "User")
    Address = apps.get_model("accounts", "Address")
    EmailAddress = apps.get_model("account", "EmailAddress")
    now = timezone.now()
    for user in User.objects.exclude(verification_deadline=None):
        first = Address.objects.filter(user=user).order_by("created", "pk").first()
        # Only an address made with the account is the one joined with: if that one was taken
        # off, a later one must not inherit the window, so nothing does.
        if first and first.created - user.date_joined <= timedelta(minutes=1):
            user.joined_with = first.address.lower()
            user.save(update_fields=["joined_with"])
        want = {
            a.lower()
            for a in Address.objects.filter(user=user, confirmed=True).values_list(
                "address", flat=True
            )
        }
        if user.joined_with and user.verification_deadline > now:
            want.add(user.joined_with)
        EmailAddress.objects.filter(user=user).exclude(email__in=want).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0029_user_on_leaderboard"),
        ("account", "0009_emailaddress_unique_primary_email"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="joined_with",
            field=models.EmailField(blank=True, max_length=254),
        ),
        migrations.RunPython(backfill, migrations.RunPython.noop),
    ]
