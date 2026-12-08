"""
club_import: load a configuration directory (config/ or an overlay) into the database.

    manage.py club_import                  the overlay if configured, else config/
    manage.py club_import /path/to/dir     an explicit directory
    manage.py club_import --reset          overwrite values and agreements changed in the interface

Idempotent. Settings are written by dotted key (TR-32). Agreement templates are versioned by
content hash (FR-21, FR-30): an unchanged file is a no-op, a changed file becomes a new
current version, and signed records keep pointing at the version they signed.

An agreement republished with changed text may carry `resign_by: YYYY-MM-DD` beside it in
club.yaml: the date by which signers of the earlier version re-sign (FR-30). The import that
follows the deploy applies it, so nothing is run on the server by hand.
"""

from __future__ import annotations

from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from apps.credentials.models import AgreementTemplate, CredentialType
from apps.credentials.services import publish_agreement
from apps.ops.config import config_dir, flatten, load_yaml
from apps.ops.models import ClubSetting
from apps.ops.templatetags.richtext import sanitise


class Command(BaseCommand):
    help = "Load club.yaml and agreement templates from a configuration directory."

    def _resign_by(self, template, configured, fallback) -> None:
        """Set a republished version's re-sign date: the agreement's own `resign_by` in
        club.yaml as written, else --resign-by where the version has none yet. Says what it set."""
        from django.utils.dateparse import parse_date

        wanted = configured or (fallback if template.resign_by is None else None)
        if not wanted:
            return
        date = parse_date(str(wanted))
        if template.version == 1:
            self.stdout.write(
                f"{template.key} version 1 has nothing earlier to re-sign; resign_by ignored"
            )
            return
        if template.resign_by != date:
            template.resign_by = date
            template.save(update_fields=["resign_by"])
            self.stdout.write(f"{template.key} version {template.version}: re-sign by {date}")

    def add_arguments(self, parser):
        parser.add_argument("directory", nargs="?", help="configuration directory")
        parser.add_argument("--reset", action="store_true", help="overwrite interface edits")
        parser.add_argument(
            "--resign-by",
            help="FR-30: a re-sign date (YYYY-MM-DD) for every republished agreement that has none yet, "
            "this run's or an earlier one's; an agreement's own resign_by in club.yaml wins. "
            "Default: existing approvals stand until their own expiry",
        )

    def handle(self, *args, **opts):
        directory = Path(opts["directory"]) if opts["directory"] else config_dir()
        try:
            data = load_yaml(directory)
        except FileNotFoundError as exc:
            raise CommandError(str(exc)) from exc

        created = updated = kept = 0
        for key, value in flatten({k: v for k, v in data.items() if k != "agreements"}).items():
            obj, was_created = ClubSetting.objects.get_or_create(key=key, defaults={"value": value})
            if was_created:
                created += 1
            elif obj.source == "interface" and not opts["reset"]:
                kept += 1
            elif obj.value != value:
                obj.value, obj.source = value, "import"
                obj.save(update_fields=["value", "source", "updated"])
                updated += 1
        self.stdout.write(
            f"settings: {created} created, {updated} updated, {kept} kept (interface edits)"
        )

        # The access groups, which is what a person may do (apps/ops/capabilities.py). A group a
        # sysadmin has edited in the interface is left alone unless --reset says otherwise.
        from apps.ops.capabilities import ensure_permissions
        from apps.ops.groups import sync as sync_groups

        ensure_permissions()

        g = sync_groups(data.get("access_groups"), reset=opts["reset"])
        self.stdout.write(
            f"access groups: {g['created']} created, {g['updated']} updated, {g['kept']} kept"
        )
        for line in g["changes"]:
            self.stdout.write(f"  {line}")

        for ct in data.get("credential_types", []):
            CredentialType.objects.update_or_create(
                key=ct["key"],
                defaults={
                    "label": ct.get("label", ct["key"]),
                    "established_by": ct.get("established_by", "agreement"),
                    "graded": bool(ct.get("graded", False)),
                    "default_expiry": ct.get("default_expiry", "one_year"),
                },
            )

        new_versions = kept_agreements = 0
        for ag in data.get("agreements", []):
            current = AgreementTemplate.objects.filter(key=ag["key"], is_current=True).first()
            # Published on the Agreements page: the page's text stands over the file's.
            if current and current.source == "interface" and not opts["reset"]:
                kept_agreements += 1
                continue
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
            current, is_new = publish_agreement(
                key=ag["key"],
                credential=credential,
                title=ag.get("title", current.title if current else ag["key"]),
                audience=ag.get("audience", []),
                html=sanitise(path.read_text(encoding="utf-8")),
            )
            new_versions += is_new
            # Applied after the version is settled, not only while writing one: the deploy imports
            # first, so a date given in a later run found the file unchanged and was lost (FR-30).
            self._resign_by(current, ag.get("resign_by"), opts.get("resign_by"))
        self.stdout.write(
            f"agreements: {new_versions} new version(s) from {directory}, "
            f"{kept_agreements} kept (published in the interface)"
        )

        from apps.comms.services import seed_templates

        c, u, k = seed_templates(reset=opts["reset"])
        self.stdout.write(
            f"message templates: {c} created, {u} updated, {k} kept (interface edits)"
        )
