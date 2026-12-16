"""Stored keys reach a page as the words the club chose for them."""

from datetime import timedelta

import pytest
from django.core.management import call_command

from apps.ops.templatetags.labels import (
    break_after_at,
    category_label,
    duration,
    job_detail,
    kind_label,
    role_label,
    role_labels,
)

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def club():
    call_command("club_import")


def test_a_key_reaches_the_page_as_its_configured_label():
    assert role_label("operator") == "Operator"
    assert category_label("student") == "Student"
    assert kind_label("operating") == "Operating"
    assert kind_label("setup") == "Setup"


def test_a_key_the_club_has_removed_still_reads_as_words():
    assert role_label("net_control") == "Net control"
    assert category_label("") == ""


def test_a_list_of_roles_reads_as_a_sentence():
    assert role_labels(["operator"]) == "Operator"
    assert role_labels(["operator", "mentor"]) == "Operator and Mentor"
    assert role_labels(["operator", "mentor", "observer"]) == "Operator, Mentor, and Observer"
    assert role_labels([]) == ""


def test_a_period_is_words_rather_than_a_python_repr():
    assert duration(timedelta(minutes=15)) == "15 minutes"
    assert duration(timedelta(hours=1)) == "1 hour"
    assert duration(timedelta(days=1)) == "1 day"
    assert duration(timedelta(seconds=90)) == "1 minute"
    assert duration(timedelta(0)) == "never"


def test_an_address_may_wrap_after_its_at_and_stays_escaped():
    assert break_after_at("ada.example@university.example") == "ada.example@<wbr>university.example"
    assert break_after_at("<b>x</b>@a.b") == "&lt;b&gt;x&lt;/b&gt;@<wbr>a.b"
    assert break_after_at("no-at-sign") == "no-at-sign"


def test_a_jobs_result_reads_as_words_not_a_dictionary():
    assert job_detail({"db": "ok", "outbox_failed_24h": 0}) == (
        "Database: ok · Messages failed in the last day: 0"
    )
    assert job_detail({"stale": []}) == "Late jobs: none"
    assert job_detail({"stale": ["notify:reminders", "digest:weekly"]}) == (
        "Late jobs: notify:reminders, digest:weekly"
    )
    assert job_detail({"invitations_deleted": 2}) == "Invitations deleted: 2"
    assert job_detail({"bytes": 2048}) == "Size: 2.0\xa0KB"
    assert job_detail({}) == ""
    assert job_detail(None) == ""
