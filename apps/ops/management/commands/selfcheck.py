"""selfcheck: the five-minute self-check (TR-33). Runs the /healthz logic in-process and fails
if the database is unreachable, so the healthchecks.io check for it goes late when the
application or its database is down. It fails too while a page has answered with a server error
in the last ten minutes, so the same check reports a broken page, and clears on its own after."""

from datetime import timedelta

from django.test import RequestFactory

from apps.ops.jobs import ScheduledCommand
from apps.ops.models import ServerError
from apps.ops.views import healthz

RECENT = timedelta(minutes=10)  # two runs: an error is reported by at least one


class Command(ScheduledCommand):
    help = "Run the /healthz check in-process and record the result (TR-33)."
    job_name = "selfcheck"

    def run_job(self, now, **options):
        response = healthz(RequestFactory().get("/healthz"))
        if response.status_code != 200:
            raise RuntimeError(
                f"/healthz returned {response.status_code}: {response.content[:200]!r}"
            )
        recent = ServerError.objects.filter(at__gt=now - RECENT, at__lte=now).count()
        if recent:
            raise RuntimeError(f"{recent} server error(s) in the last ten minutes")
        import json

        body = json.loads(response.content)
        return {"db": body.get("db"), "outbox_failed_24h": body.get("outbox_failed_24h")}
