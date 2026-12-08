"""A55: an installation already sending mail was set up before the checklist existed, so it is
marked set up rather than shown the checklist and kept from switching its mail on again."""

import datetime

from django.db import migrations


def mark(apps, schema_editor):
    ClubSetting = apps.get_model("ops", "ClubSetting")
    delivery = ClubSetting.objects.filter(key="defaults.email_delivery").first()
    if delivery and str(delivery.value).lower() == "on":
        ClubSetting.objects.get_or_create(
            key="club.set_up_on",
            defaults={"value": datetime.date.today().isoformat(), "source": "interface"},
        )


class Migration(migrations.Migration):
    dependencies = [("ops", "0013_agreement_text_in_the_capability")]
    operations = [migrations.RunPython(mark, migrations.RunPython.noop)]
