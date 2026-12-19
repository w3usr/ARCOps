"""What account pages say and do matches what the person sees: dates on their own clock, text
that the code bears out, exports gated by the permission that covers what they hold."""

from datetime import UTC, datetime

import pytest
from django.test import Client

from apps.accounts.models import EntryLink, User

pytestmark = pytest.mark.django_db

EVENING = datetime(2026, 12, 5, 0, 30, tzinfo=UTC)  # 7:30 PM on 4 Dec in New York


def _client(u, zone="America/New_York"):
    c = Client()
    c.force_login(u)
    c.cookies["tz"] = zone
    return c


@pytest.fixture
def officer():
    return User.objects.create_user(
        "off@example.org", "pw-Testing-123", groups=["officer"], first_name="Ann", last_name="Lee"
    )


def test_an_entry_link_runs_to_the_end_of_the_chosen_day_on_the_officers_clock(
    officer, monkeypatch
):
    monkeypatch.setattr("django.utils.timezone.now", lambda: EVENING)
    r = _client(officer).post(
        "/me/entry-links/",
        {"label": "Evening meeting", "kind": "community", "expires_at": "2026-12-05"},
    )
    assert "Choose a date in the future" not in r.content.decode()
    link = EntryLink.objects.get(label="Evening meeting")
    # 11:59 PM on 5 Dec in New York is 4:59 AM on 6 Dec in UTC.
    assert link.expires_at.astimezone(UTC).replace(microsecond=0) == datetime(
        2026, 12, 6, 4, 59, 59, tzinfo=UTC
    )


def test_an_entry_link_ending_on_a_day_whose_last_hour_happens_twice_is_saved(officer, monkeypatch):
    """In Santiago the clocks go back at midnight on 3 Apr 2027, so 11:59 PM that day happens
    twice. The link runs to the later of the two, rather than the page failing."""
    monkeypatch.setattr("django.utils.timezone.now", lambda: datetime(2027, 3, 1, tzinfo=UTC))
    r = _client(officer, "America/Santiago").post(
        "/me/entry-links/",
        {"label": "Autumn meeting", "kind": "community", "expires_at": "2027-04-03"},
    )
    assert r.status_code == 200
    link = EntryLink.objects.get(label="Autumn meeting")
    # The second 11:59 PM, at -04:00, is 3:59 AM on 4 Apr in UTC.
    assert link.expires_at.astimezone(UTC).replace(microsecond=0) == datetime(
        2027, 4, 4, 3, 59, 59, tzinfo=UTC
    )


def test_an_entry_link_cannot_end_today_on_the_officers_clock(officer, monkeypatch):
    monkeypatch.setattr("django.utils.timezone.now", lambda: EVENING)
    r = _client(officer).post(
        "/me/entry-links/",
        {"label": "Too soon", "kind": "community", "expires_at": "2026-12-04"},
    )
    assert "Choose a date in the future" in r.content.decode()
    assert not EntryLink.objects.filter(label="Too soon").exists()


def _unverified(n):
    from django.utils import timezone

    from apps.factories import UserFactory

    for _ in range(n):
        UserFactory(verification_deadline=timezone.now())


def _queries(client, url):
    from django.db import connection
    from django.test.utils import CaptureQueriesContext

    client.get(url)  # the first request also reads what is cached for the next ones
    with CaptureQueriesContext(connection) as got:
        assert client.get(url).status_code == 200
    return len(got)


def test_the_directory_reads_every_unverified_badge_without_a_query_per_member(officer):
    c = _client(officer)
    _unverified(2)
    few = _queries(c, "/members/")
    _unverified(6)
    assert _queries(c, "/members/") == few


def _course(officer, students):
    from datetime import timedelta

    from django.utils import timezone

    from apps.events.models import Event, Location, Position, SignUp
    from apps.events.services.slots import generate_slots
    from apps.factories import UserFactory

    link, _ = EntryLink.objects.get_or_create(
        label="PHYS 101",
        defaults={
            "kind": "class",
            "required_domain": "example.org",
            "expires_at": timezone.now() + timedelta(days=9),
            "created_by": officer,
        },
    )
    ev = Event.objects.create(title="Field Day", state=Event.State.PUBLISHED, created_by=officer)
    ev.start = datetime(2027, 6, 26, 18, 0, tzinfo=UTC)
    ev.end = ev.start + timedelta(hours=1)
    ev.save(update_fields=["start", "end"])
    pos = Position.objects.create(location=Location.objects.create(event=ev, name="Tent"), name="A")
    slot = generate_slots(ev, [pos], minutes=60)[0]
    for _ in range(students):
        SignUp.objects.create(slot=slot, user=UserFactory(joined_via=link), role="operator")


def test_the_hours_export_reads_every_address_without_a_query_per_member(officer):
    c = _client(officer)
    _course(officer, 2)
    few = _queries(c, "/members/hours/?course=PHYS%20101&format=csv")
    _course(officer, 6)
    assert _queries(c, "/members/hours/?course=PHYS%20101&format=csv") == few


def test_a_reports_only_level_reads_the_hours_but_not_the_export_with_addresses(officer):
    from django.contrib.auth.models import Group, Permission

    from apps.ops.capabilities import APP_LABEL

    Group.objects.create(name="reporters").permissions.set(
        Permission.objects.filter(
            content_type__app_label=APP_LABEL, codename__in=["view_directory", "view_reports"]
        )
    )
    reporter = User.objects.create_user(
        "rep@example.org", "pw-Testing-123", groups=["reporters"], first_name="Rae", last_name="Po"
    )
    _course(officer, 1)
    c = _client(reporter)
    page = c.get("/members/hours/?course=PHYS%20101")
    assert page.status_code == 200 and "Download CSV" not in page.content.decode()
    assert c.get("/members/hours/?course=PHYS%20101&format=csv").status_code == 404
    page = _client(officer).get("/members/hours/?course=PHYS%20101")
    assert "Download CSV" in page.content.decode()


def test_the_signed_copy_is_offered_only_to_whoever_may_open_it(officer):
    from apps.credentials.models import SignedAgreement
    from apps.credentials.tests.test_phase4 import _setup

    _, _, t_st, _ = _setup()
    mem = User.objects.create_user(
        "mem@example.org", "pw-Testing-123", groups=["member"], first_name="Mo", last_name="Lund"
    )
    a = SignedAgreement.objects.create(
        user=mem,
        template=t_st,
        credential=t_st.credential,
        signer_name="Mo Lund",
        content_hash=t_st.content_hash,
    )
    advisor = User.objects.create_user(
        "adv@example.org", "pw-Testing-123", groups=["advisor"], first_name="Al", last_name="Vey"
    )
    pdf = f"/credentials/agreements/{a.pk}/pdf/"
    for page in (f"/members/{mem.pk}/", f"/members/{mem.pk}/edit/"):
        assert pdf not in _client(officer).get(page).content.decode(), page
        assert pdf in _client(advisor).get(page).content.decode(), page
    assert pdf in _client(mem).get(f"/members/{mem.pk}/").content.decode()


def _join_link(officer):
    from datetime import timedelta

    from django.utils import timezone

    from apps.accounts import entry

    return entry.create_link(
        officer,
        label="Open house",
        kind="community",
        expires_at=timezone.now() + timedelta(days=30),
    )


def test_the_join_pages_say_what_other_members_see(officer):
    """The directory shows the name a member goes by with the surname's initial, the callsign,
    the license class and club positions; rosters show who signed up; the leaderboard, the hours."""
    from datetime import timedelta

    from django.utils import timezone

    from apps.accounts.models import Invitation

    link = _join_link(officer)
    inv = Invitation.objects.create(
        email="new@example.org",
        category="student",
        issued_by=officer,
        expires_at=timezone.now() + timedelta(days=9),
    )
    for url in (f"/join/{link.token}/form/", f"/me/invite/{inv.token}/"):
        page = Client().get(url).content.decode()
        assert "Other members see only your first name" not in page, url
        assert "the initial of your last name" in page and "club position" in page, url


def test_a_minor_joining_by_link_is_told_to_ask_for_an_invitation_in_a_guardians_name(officer):
    link = _join_link(officer)
    page = " ".join(
        Client()
        .post(
            f"/join/{link.token}/form/",
            {
                "callsign": "",
                "first_name": "Kit",
                "middle_name": "",
                "last_name": "Young",
                "preferred_name": "",
                "cell_phone": "",
                "password1": "a-Long-Password-77!",
                "password2": "a-Long-Password-77!",
                "consent": "on",
                "email": "kit@example.org",
                "under_18": "on",
            },
        )
        .content.decode()
        .split()
    )
    assert "will complete it with the guardian" not in page
    assert "invitation in your parent's or guardian's name" in page
    assert not User.objects.filter(first_name="Kit").exists()


def test_closing_an_account_does_not_promise_an_archive_it_does_not_make(officer):
    for page in (
        _client(officer).get("/me/edit/").content.decode(),
        Client().get("/help/account/").content.decode(),
    ):
        assert "your record is archived" not in page


def test_a_failed_verification_link_is_not_titled_address_confirmed():
    page = Client().get("/verify/not-a-token/").content.decode()
    title = page[page.index("<title>") : page.index("</title>")]
    assert "Address confirmed" not in title and "not valid" in title
