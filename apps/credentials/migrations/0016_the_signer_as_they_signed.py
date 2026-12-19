"""A signature keeps the callsign and address its account had when it was signed."""

from django.db import migrations, models


def fill_from_the_account(apps, schema_editor):
    # The account as it is now is the best record there is of the ones signed before this.
    SignedAgreement = apps.get_model("credentials", "SignedAgreement")
    Address = apps.get_model("accounts", "Address")
    for a in SignedAgreement.objects.select_related("user").filter(signer_email=""):
        rows = list(Address.objects.filter(user_id=a.user_id))
        # The address User.email shows: confirmed and receiving mail, else confirmed, else any.
        shown = next(
            (r for r in rows if r.confirmed and r.delivery),
            next((r for r in rows if r.confirmed), rows[0] if rows else None),
        )
        a.signer_callsign = a.user.callsign or ""
        a.signer_email = shown.address if shown else ""
        a.save(update_fields=["signer_callsign", "signer_email"])


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0030_user_joined_with"),
        ("credentials", "0015_agreement_drafts"),
    ]

    operations = [
        migrations.AddField(
            model_name="signedagreement",
            name="signer_callsign",
            field=models.CharField(blank=True, db_default="", default="", max_length=12),
        ),
        migrations.AddField(
            model_name="signedagreement",
            name="signer_email",
            field=models.EmailField(blank=True, db_default="", default="", max_length=254),
        ),
        migrations.RunPython(fill_from_the_account, migrations.RunPython.noop),
    ]
