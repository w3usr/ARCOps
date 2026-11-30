"""outbox:send (FR-75, FR-44): deliver the mail a page queued rather than sent in the request."""

from apps.comms.services import deliver_queued
from apps.ops.jobs import ScheduledCommand


class Command(ScheduledCommand):
    help = "Send the messages a page queued: announcements and an event's publication."
    job_name = "outbox:send"

    def run_job(self, now, **options):
        return {"sent": deliver_queued()}
