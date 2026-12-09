"""A page that fails with a server error is counted, and the five-minute self-check fails while
any are recent, so the alert the club already has for it says so (TR-33). Without this, a
broken page went unnoticed until someone mentioned it."""

import pytest
from django.test import Client
from django.urls import path

from config.urls import urlpatterns as app_urls

pytestmark = pytest.mark.django_db


def broken(request):
    raise RuntimeError("a bug in a page")


urlpatterns = [path("broken/", broken), *app_urls]


@pytest.mark.urls(__name__)
def test_a_page_that_fails_is_counted_in_the_health_check():
    c = Client(raise_request_exception=False)
    assert c.get("/healthz").json()["server_errors_24h"] == 0
    assert c.get("/broken/").status_code == 500
    assert c.get("/healthz").json()["server_errors_24h"] == 1


@pytest.mark.urls(__name__)
def test_the_self_check_fails_while_a_server_error_is_recent():
    from datetime import timedelta

    from django.core.management import call_command
    from django.core.management.base import CommandError
    from django.utils import timezone

    call_command("selfcheck")  # nothing has failed
    Client(raise_request_exception=False).get("/broken/")
    with pytest.raises(CommandError, match="server error"):
        call_command("selfcheck")
    call_command("selfcheck", now=(timezone.now() + timedelta(minutes=11)).isoformat())


@pytest.mark.urls(__name__)
def test_a_counted_server_error_is_kept_thirty_days():
    from datetime import timedelta

    from django.utils import timezone

    from apps.ops.retention import apply

    c = Client(raise_request_exception=False)
    c.get("/broken/")
    assert apply(timezone.now() + timedelta(days=29))["server_errors_deleted"] == 0
    assert apply(timezone.now() + timedelta(days=31))["server_errors_deleted"] == 1


def test_the_drill_is_counted_as_a_real_server_error_would_be():
    """T30's drill: an operator proves the alert end to end without breaking a page."""
    from django.core.management import call_command
    from django.core.management.base import CommandError

    call_command("server_error_drill")
    assert Client().get("/healthz").json()["server_errors_24h"] == 1
    with pytest.raises(CommandError, match="1 server error"):
        call_command("selfcheck")
