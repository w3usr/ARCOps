"""
club_import: create a club in an empty database, once (technical addendum A36).

    manage.py club_import                  from the generic defaults in config/
    manage.py club_import /path/to/dir     from a directory laid out the same way

It writes the club's settings, access groups, credentials and agreements, and copies the images
a directory's `branding` names to where Settings keeps uploads.
After that the database is the only place they live: Settings, Permission levels, Agreement
text and Message text edit them, and nothing reads the files again. Run on a database that
already holds a club, it says so and changes nothing, so a deploy that still calls it is safe.

What a new release adds (a capability, a message template, a setting's default) reaches a
club without it: see apps/ops/apps.py and `setting()`.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from django.conf import settings as dj
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.credentials.models import CredentialType
from apps.credentials.services import publish_agreement, sync_credential_types
from apps.ops.config import BRANDING_IMAGES, flatten, load_yaml, setting
from apps.ops.models import ClubSetting
from apps.ops.templatetags.richtext import sanitise


class Command(BaseCommand):
    help = "Create the club from a configuration directory, once, in an empty database."

    def add_arguments(self, parser):
        parser.add_argument("directory", nargs="?", help="configuration directory")

    def _bring_images(self, directory: Path, branding: dict) -> None:
        """A directory's own images go where Settings keeps uploads (MEDIA_ROOT/branding/), and
        the setting is pointed there, so they are the club's data like any later upload."""
        from apps.ops.views_settings import IMAGE_TYPES

        folder = dj.MEDIA_ROOT / "branding"
        for key in BRANDING_IMAGES:
            source = directory / str(branding.get(key) or "")
            if not branding.get(key) or not source.is_file():
                continue
            if source.suffix.lower() not in IMAGE_TYPES.values():
                self.stderr.write(
                    f"branding.{key}: not an image type Settings takes, skipped: {source}"
                )
                continue
            folder.mkdir(parents=True, exist_ok=True)
            for old in folder.glob(key + ".*"):  # one file per key, as an upload keeps it
                old.unlink()
            shutil.copyfile(source, folder / (key + source.suffix.lower()))
            branding[key] = f"media/branding/{key}{source.suffix.lower()}"
            self.stdout.write(f"branding.{key}: from {source.name}")

    @transaction.atomic  # all or nothing: a half-made club would read as "already set up"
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

        if directory != dj.CLUB_DEFAULTS_DIR:
            self._bring_images(directory, data.get("branding") or {})

        created = 0
        for key, value in flatten({k: v for k, v in data.items() if k != "agreements"}).items():
            created += ClubSetting.objects.get_or_create(key=key, defaults={"value": value})[1]
        self.stdout.write(f"settings: {created} created")

        # The access groups, which is what a person may do (apps/ops/capabilities.py). Their
        # permission rows and the message templates were written by `migrate` (apps/ops/apps.py).
        from apps.ops.groups import sync as sync_groups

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
