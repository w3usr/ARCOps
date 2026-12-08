"""
club_import: create a club in an empty database, once (technical addendum A36).

    manage.py club_import                  from the generic defaults in config/
    manage.py club_import /path/to/dir     from a directory laid out the same way

It writes the club's settings, access groups, credentials, agreements and message templates.
After that the database is the only place they live: Settings, Permission levels, Agreement
text and Message text edit them, and nothing reads the files again. Run on a database that
already holds a club, it says so and changes nothing, so a deploy that still calls it is safe.

What a new release adds (a capability, a message template, a setting's default) reaches a
club without it: see apps/ops/apps.py and `setting()`.
"""

from __future__ import annotations

from pathlib import Path

from django.conf import settings as dj
from django.core.management.base import BaseCommand, CommandError

from apps.credentials.models import CredentialType
from apps.credentials.services import publish_agreement, sync_credential_types
from apps.ops.config import flatten, load_yaml, setting
from apps.ops.models import ClubSetting
from apps.ops.templatetags.richtext import sanitise


class Command(BaseCommand):
    help = "Create the club from a configuration directory, once, in an empty database."

    def add_arguments(self, parser):
        parser.add_argument("directory", nargs="?", help="configuration directory")

    def handle(self, *args, **opts):
        if ClubSetting.objects.filter(key="club.name").exists():
            self.stdout.write(
                "A club is already set up in this database; nothing imported. Its settings, "
                "levels, agreements and messages are edited in the interface."
            )
            return
        directory = Path(opts["directory"]) if opts["directory"] else dj.CLUB_DEFAULTS_DIR
        try:
            data = load_yaml(directory)
        except FileNotFoundError as exc:
            raise CommandError(str(exc)) from exc

        created = 0
        for key, value in flatten({k: v for k, v in data.items() if k != "agreements"}).items():
            created += ClubSetting.objects.get_or_create(key=key, defaults={"value": value})[1]
        self.stdout.write(f"settings: {created} created")

        # The access groups, which is what a person may do (apps/ops/capabilities.py).
        from apps.ops.capabilities import ensure_permissions
        from apps.ops.groups import sync as sync_groups

        ensure_permissions()
        g = sync_groups(data.get("access_groups"))
        self.stdout.write(f"access groups: {g['created']} created, {g['updated']} updated")
        for line in g["changes"]:
            self.stdout.write(f"  {line}")

        sync_credential_types(setting("credential_types", []))

        published = 0
        for ag in data.get("agreements", []):
            path = directory / ag["file"]
            if not path.exists():
                self.stderr.write(f"agreement file missing, skipped: {path}")
                continue
            try:
                credential = CredentialType.objects.get(key=ag["credential"])
            except CredentialType.DoesNotExist as exc:
                raise CommandError(
                    f"agreement {ag['key']} names unknown credential {ag['credential']}"
                ) from exc
            published += publish_agreement(
                key=ag["key"],
                credential=credential,
                title=ag.get("title", ag["key"]),
                audience=ag.get("audience", []),
                html=sanitise(path.read_text(encoding="utf-8")),
            )[1]
        self.stdout.write(f"agreements: {published} published from {directory}")

        from apps.comms.services import seed_templates

        c, _, _ = seed_templates()
        self.stdout.write(f"message templates: {c} created")
