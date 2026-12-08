from django.apps import AppConfig
from django.db.models.signals import post_migrate


def bring_the_application_up_to_date(sender, **kwargs):
    """After every `migrate`, which every deploy runs: the capabilities this release declares
    and the message templates it ships, both added without touching what a club changed. The
    club's own settings are never read from a file again after it is created (technical addendum A36)."""
    from apps.comms.services import seed_templates

    from .capabilities import ensure_permissions

    ensure_permissions()
    seed_templates()


class OpsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.ops"

    def ready(self):
        post_migrate.connect(bring_the_application_up_to_date, sender=self)
