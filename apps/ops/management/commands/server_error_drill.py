"""server_error_drill: one deliberate server error, to prove the alert end to end (TR-33, A37).

It sends one request through the application's own middleware to a page that fails, so it is
counted as a real one would be: /healthz shows it, and the self-check fails for ten minutes and
alerts through healthchecks.io where a ping key is set. No real page is broken, and nothing
else is written but the one count, kept thirty days like any other."""

from django.conf import settings
from django.core.management.base import BaseCommand
from django.test import Client, override_settings
from django.urls import path

from config.urls import urlpatterns as app_urls


def _fails(request):
    raise RuntimeError("server_error_drill: a deliberate server error")


urlpatterns = [path("server-error-drill/", _fails), *app_urls]


class Command(BaseCommand):
    help = "Cause one counted server error, to check that the self-check's alert fires (TR-33)."

    def handle(self, *args, **options):
        # Any host the installation answers to; a wildcard entry is made concrete.
        host = next(
            (h.lstrip(".") or "localhost" for h in settings.ALLOWED_HOSTS if h != "*"), "localhost"
        )
        with override_settings(ROOT_URLCONF=__name__):
            status = (
                Client(raise_request_exception=False, HTTP_HOST=host)
                .get("/server-error-drill/", secure=True)
                .status_code
            )
        if status != 500:
            raise RuntimeError(f"the drill's page answered {status}, not 500; nothing was counted")
        self.stdout.write(
            "server_error_drill: one server error counted; /healthz shows it, and selfcheck "
            "fails for the next ten minutes."
        )
