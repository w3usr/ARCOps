"""Entry links (FR-119, FR-120), the Provisional level and its review (FR-121), the mentor-needs
page (FR-123)."""

import re
from datetime import UTC, datetime, timedelta

import pytest
from django.test import Client
from django.utils import timezone

from apps.accounts import entry
from apps.accounts.models import EntryLink, User
from apps.comms.models import Outbox
from apps.events.models import Event, Location, Position, RoleCapacity
from apps.events.services.slots import generate_slots
from apps.ops.models import ClubSetting

pytestmark = pytest.mark.django_db

FORM = {
    "callsign": "",
    "first_name": "New",
    "middle_name": "",
    "last_name": "Person",
    "preferred_name": "",
    "cell_phone": "",
    "password1": "a-Long-Password-77!",
    "password2": "a-Long-Password-77!",
    "consent": "on",
}


@pytest.fixture
def world():
    ClubSetting.objects.update_or_create(
        key="trusted_email_domains", defaults={"value": ["uni.example"]}
    )
    ClubSetting.objects.update_or_create(
        key="club.timezone", defaults={"value": "America/New_York"}
    )
    ClubSetting.objects.update_or_create(
        key="member_categories",
        defaults={
            "value": [
                {"key": "student", "label": "Student", "email_domain": "uni.example"},
                {"key": "faculty", "label": "Faculty"},
                {"key": "community", "label": "Community Member"},
            ]
        },
    )
    ClubSetting.objects.update_or_create(
        key="slot_roles",
        defaults={
            "value": [
                {"key": "operator", "label": "Operator", "on_air": True},
                {"key": "mentor", "label": "Mentor", "on_air": True, "requires_license": True},
            ]
        },
    )
    off = User.objects.create_user(
        "off@uni.example",
        "pw-Testing-123",
        groups=["officer"],
        first_name="Ann",
        last_name="Officer",
    )
    ev = Event.objects.create(
        title="RTTY", state=Event.State.PUBLISHED, created_by=off, min_license_class="General"
    )
    start = datetime(2027, 9, 25, 0, 0, tzinfo=UTC)
    ev.start, ev.end = start, start + timedelta(hours=3)
    ev.save(update_fields=["start", "end"])
    loc = Location.objects.create(event=ev, name="Station, Room 596")
    pos = Position.objects.create(location=loc, name="Run")
    for s in generate_slots(ev, [pos], minutes=60):
        RoleCapacity.objects.create(slot=s, role="operator", capacity=2)
        RoleCapacity.objects.create(slot=s, role="mentor", capacity=1)
    return {"off": off, "ev": ev}


def _as(u, view="sysadmin"):
    c = Client()
    c.force_login(u)
    if u.is_superuser:
        session = c.session  # the level a sysadmin's session acts at
        session["acting_view"] = view
        session.save()
    return c


def _link(off, kind, **kw):
    return entry.create_link(
        off,
        label=kw.pop("label", "TEST 101"),
        kind=kind,
        expires_at=timezone.now() + timedelta(days=30),
        **kw,
    )


def test_officer_creates_links_and_the_page_lists_them(world):
    c = _as(world["off"])
    r = c.post(
        "/me/entry-links/",
        {
            "label": "PHYS 101 Fall",
            "kind": "class",
            "required_domain": "uni.example",
            "expires_at": "2030-01-01",
            "cap": "5",
            "landing_event": world["ev"].pk,
        },
    )
    link = EntryLink.objects.get(label="PHYS 101 Fall")
    body = r.content.decode()
    assert (
        f"/join/{link.token}/" in body and link.required_domain == "uni.example" and link.cap == 5
    )
    r = c.post(
        "/me/entry-links/",
        {"label": "No domain", "kind": "class", "required_domain": "", "expires_at": "2030-01-01"},
    )
    assert "needs a trusted domain" in r.content.decode()
    assert (
        _as(User.objects.create_user("m@x.example", "pw-Testing-123", groups=["member"]))
        .get("/me/entry-links/")
        .status_code
        == 404
    )


def test_class_link_admits_at_once_with_a_verification_deadline(world):
    link = _link(world["off"], "class", required_domain="uni.example", landing_event=world["ev"])
    c = Client()
    r = c.post(
        f"/join/{link.token}/form/", {**FORM, "email": "kid@home.example", "category": "student"}
    )
    assert (
        "is for uni.example addresses" in r.content.decode()
        and not User.objects.by_address("kid@home.example").exists()
    )
    r = c.post(
        f"/join/{link.token}/form/", {**FORM, "email": "kid@uni.example", "category": "student"}
    )
    assert r.status_code == 302 and r["Location"] == f"/events/{world['ev'].pk}/"
    u = User.objects.by_address("kid@uni.example").get()
    assert (
        u.in_group("member")
        and u.joined_via == link
        and u.addresses.get(address="kid@uni.example").kind == "institution"
    )
    assert u.verification_deadline and not u.has_confirmed_address
    assert Outbox.objects.filter(user=u, subject__startswith="Confirm your address").exists()
    # Signed in already; the roster works; the sign-in address is verified by the token.
    assert c.get(f"/events/{world['ev'].pk}/").status_code == 200
    token = entry.verification_token(u)
    assert c.get(f"/verify/{token}/").status_code == 200
    u.refresh_from_db()
    assert u.has_confirmed_address


def test_overdue_verification_pauses_sign_in_until_an_officer_waives_it(world):
    link = _link(world["off"], "class", required_domain="uni.example")
    c = Client()
    c.post(
        f"/join/{link.token}/form/", {**FORM, "email": "late@uni.example", "category": "student"}
    )
    u = User.objects.by_address("late@uni.example").get()
    u.verification_deadline = timezone.now() - timedelta(hours=1)
    u.save()
    r = c.get("/events/")
    assert r.status_code == 302 and "/accounts/login/" in r["Location"]
    _as(world["off"]).post(f"/members/{u.pk}/edit/", {"action": "mark_verified"})
    u.refresh_from_db()
    assert u.has_confirmed_address and not u.verification_overdue
    c2 = _as(u)
    assert c2.get("/events/").status_code == 200
    # and the whole-link waiver
    c.post(
        f"/join/{link.token}/form/", {**FORM, "email": "late2@uni.example", "category": "student"}
    )
    _as(world["off"]).post(f"/me/entry-links/{link.pk}/", {"action": "verify_all"})
    assert User.objects.by_address("late2@uni.example").get().has_confirmed_address


def test_a_signed_in_visitor_is_asked_to_sign_out_before_joining_through_a_link(world):
    link = _link(world["off"], "class", required_domain="uni.example")
    c = _as(world["off"])
    body = c.get(f"/join/{link.token}/form/").content.decode()
    assert "You are signed in as" in body and 'name="password1"' not in body
    c.post(
        f"/join/{link.token}/form/", {**FORM, "email": "fresh@uni.example", "category": "student"}
    )
    assert not User.objects.by_address("fresh@uni.example").exists()
    assert int(c.session["_auth_user_id"]) == world["off"].pk


def test_closed_links_admit_nobody(world):
    link = _link(world["off"], "class", required_domain="uni.example", cap=1)
    c = Client()
    c.post(f"/join/{link.token}/form/", {**FORM, "email": "one@uni.example", "category": "student"})
    assert Client().get(f"/join/{link.token}/form/").status_code == 410  # cap reached
    link2 = _link(world["off"], "community", label="FRC")
    _as(world["off"]).post(f"/me/entry-links/{link2.pk}/", {"action": "pause"})
    r = Client().get(f"/join/{link2.token}/")
    assert "paused" in r.content.decode()
    # A 410 is cacheable by default, so a browser kept showing it after Resume (FR-119).
    assert "no-store" in r["Cache-Control"]
    _as(world["off"]).post(f"/me/entry-links/{link2.pk}/", {"action": "revoke"})
    assert Client().get(f"/mentors/{link2.token}/").status_code == 410


def test_community_link_makes_a_provisional_member_after_verification_and_officers_hear(world):
    link = _link(world["off"], "community", label="FRC 2026")
    c = Client()
    assert c.get(f"/join/{link.token}/")["Location"] == f"/mentors/{link.token}/"
    page = c.get(f"/mentors/{link.token}/").content.decode()
    assert "Mentors wanted" in page and "RTTY" in page and "mentor seat" in page
    assert "Room 596" not in page and "Ann" not in page  # no room, no names for outsiders
    r = c.post(f"/join/{link.token}/form/", {**FORM, "email": "ham@gmail.example"})
    assert "Check your email" in r.content.decode()
    u = User.objects.by_address("ham@gmail.example").get()
    assert not u.is_active and not u.has_access and u.category == "community"
    assert Client().login(email="ham@gmail.example", password=FORM["password1"]) is False
    r = c.get(f"/verify/{entry.verification_token(u)}/")
    assert "provisional" in r.content.decode().lower()
    u.refresh_from_db()
    assert u.is_active and u.in_group("provisional") and u.has_confirmed_address
    assert Outbox.objects.filter(
        user=world["off"], subject__startswith="New provisional member"
    ).exists()
    assert int(c.session["_auth_user_id"]) == u.pk  # the first activation signs in
    # The same link again, say forwarded: verified already, and nobody is signed in by it.
    again = Client()
    again.get(f"/verify/{entry.verification_token(u)}/")
    assert "_auth_user_id" not in again.session
    # Officer's Home lists them; the member page offers admit and decline.
    body = _as(world["off"]).get("/").content.decode()
    assert "waiting for review" in body and "New Person" in body
    # Nor does a replay bring the account back once it is archived.
    u.is_active, u.archived_at = False, timezone.now()
    u.save(update_fields=["is_active", "archived_at"])
    u.groups.clear()
    Client().get(f"/verify/{entry.verification_token(u)}/")
    u.refresh_from_db()
    assert not u.is_active and not u.has_access


def test_provisional_sees_counts_not_names_and_no_directory_or_agreements(world):
    link = _link(world["off"], "community", label="FRC 2026")
    prov = User.objects.create_user(
        "p@gmail.example",
        "pw-Testing-123",
        groups=["provisional"],
        first_name="Pat",
        last_name="Prov",
        joined_via=link,
    )
    mem = User.objects.create_user(
        "s@uni.example",
        "pw-Testing-123",
        groups=["member"],
        first_name="Stu",
        last_name="Dent",
        callsign="N0STU",
    )
    from apps.events.models import SignUp, Slot

    slot = Slot.objects.filter(position__location__event=world["ev"]).first()
    SignUp.objects.create(slot=slot, user=mem, role="operator")
    c = _as(prov)
    body = c.get(f"/events/{world['ev'].pk}/").content.decode()
    assert "Stu" not in body and "N0STU" not in body and "1 U" in body
    assert (
        c.get("/members/").status_code == 404
        and c.get("/credentials/agreements/").status_code == 404
    )
    assert ">Members<" not in body and ">Agreements<" not in body
    # once admitted, names appear
    _as(world["off"]).post(f"/members/{prov.pk}/edit/", {"action": "admit"})
    prov.refresh_from_db()
    assert prov.in_group("member")
    body = _as(prov).get(f"/events/{world['ev'].pk}/").content.decode()
    assert "Stu N0STU (U)" in re.sub(r"<[^>]+>", "", body)  # the letter is its own span (278)
    assert Outbox.objects.filter(user=prov, subject__startswith="Welcome").exists()


def test_decline_sets_no_access_with_a_reason(world):
    prov = User.objects.create_user(
        "q@gmail.example",
        "pw-Testing-123",
        groups=["provisional"],
        first_name="Q",
        last_name="R",
    )
    _as(world["off"]).post(
        f"/members/{prov.pk}/edit/", {"action": "decline", "reason": "not this season"}
    )
    prov.refresh_from_db()
    assert not prov.has_access
    assert "not this season" in Outbox.objects.get(user=prov).body_html


def test_existing_address_gets_the_same_page_and_an_email(world):
    link = _link(world["off"], "class", required_domain="uni.example")
    r = Client().post(
        f"/join/{link.token}/form/", {**FORM, "email": "off@uni.example", "category": "student"}
    )
    assert "Check your email" in r.content.decode()
    assert Outbox.objects.filter(
        user=world["off"], body_html__contains="already has an account"
    ).exists()


def test_nobody_admits_themselves_or_waives_their_own_verification(world):
    prov = User.objects.create_user(
        "self@gmail.example",
        "pw-Testing-123",
        groups=["provisional"],
        first_name="S",
        last_name="F",
    )
    c = _as(prov)
    assert "Admit as member" not in c.get(f"/members/{prov.pk}/edit/").content.decode()
    for action in ("admit", "decline"):
        assert c.post(f"/members/{prov.pk}/edit/", {"action": action}).status_code == 404
    prov.refresh_from_db()
    assert prov.is_provisional

    link = _link(world["off"], "class", required_domain="uni.example")
    c = Client()
    c.post(f"/join/{link.token}/form/", {**FORM, "email": "own@uni.example", "category": "student"})
    u = User.objects.by_address("own@uni.example").get()
    assert "Mark address verified" not in c.get(f"/members/{u.pk}/edit/").content.decode()
    assert c.post(f"/members/{u.pk}/edit/", {"action": "mark_verified"}).status_code == 404
    u.refresh_from_db()
    assert not u.has_confirmed_address


def test_a_level_that_may_open_member_pages_reviews_provisional_members(world):
    """Home lists the members waiting for review to anyone who can open a member's page, so that
    is enough to admit or decline them: the edit page opens for a provisional account, and for
    nobody else's, since such a reader has nothing else to change."""
    from django.contrib.auth.models import Group, Permission

    from apps.ops.capabilities import APP_LABEL

    readers = Group.objects.create(name="readers")
    readers.permissions.set(
        Permission.objects.filter(
            content_type__app_label=APP_LABEL,
            codename__in=["view_directory", "view_member_records"],
        )
    )
    reader = User.objects.create_user(
        "reader@uni.example", "pw-Testing-123", groups=["readers"], first_name="Re", last_name="Ad"
    )
    prov = User.objects.create_user(
        "p@gmail.example", "pw-Testing-123", groups=["provisional"], first_name="P", last_name="V"
    )
    c = _as(reader)
    assert "Provisional members waiting for review" in c.get("/").content.decode()
    assert f'href="/members/{prov.pk}/edit/"' in c.get(f"/members/{prov.pk}/").content.decode()
    page = c.get(f"/members/{prov.pk}/edit/").content.decode()
    assert "Admit as member" in page
    assert ">Save</button>" not in page  # nothing of the account's own is theirs to change
    c.post(f"/members/{prov.pk}/edit/", {"action": "admit"})
    prov.refresh_from_db()
    assert not prov.is_provisional
    assert c.get(f"/members/{world['off'].pk}/edit/").status_code == 404


def test_marking_verified_names_a_clash_instead_of_failing_and_changes_nothing(world):
    from apps.accounts import addresses

    holder = User.objects.create_user("holder@example.org", "pw-Testing-123", groups=["member"])
    u = User.objects.create_user("new@uni.example", "pw-Testing-123", groups=["member"])
    addresses.add(u, "a-free@example.org")
    addresses.add(u, "z-held@example.org")
    addresses.add(holder, "z-held@example.org", confirmed=True)
    u.joined_with = "z-held@example.org"  # the waiver is for the address joined with
    u.save(update_fields=["joined_with"])
    r = _as(world["off"]).post(f"/members/{u.pk}/edit/", {"action": "mark_verified"}, follow=True)
    assert r.status_code == 200
    assert "Another account has already confirmed that address." in r.content.decode()
    assert not u.addresses.filter(address="a-free@example.org", confirmed=True).exists()


def test_the_waiver_vouches_only_for_the_address_joined_with(world):
    """An address added after joining is only the joiner's word for it: an officer's waiver, for
    the whole link or for one account, must not confirm it as theirs."""
    from django.contrib.auth.models import Group

    from apps.accounts import addresses

    link = _link(world["off"], "class", required_domain="uni.example")
    joined = []
    for who in ("kid", "gone", "peer"):
        form = {**FORM, "email": f"{who}@uni.example", "category": "student"}
        Client().post(f"/join/{link.token}/form/", form)
        joined.append(User.objects.by_address(f"{who}@uni.example").get())
    kid, gone, peer = joined
    addresses.add(kid, "other@uni.example", actor=kid)
    addresses.add(gone, "other@uni.example", actor=gone)
    addresses.remove(gone, "gone@uni.example", actor=gone)
    peer.groups.set(Group.objects.filter(name="officer"))  # not below the officer who waives
    c = _as(world["off"])
    c.post(f"/me/entry-links/{link.pk}/", {"action": "verify_all"})
    assert addresses.confirmed(kid) == {"kid@uni.example"}
    assert not addresses.confirmed(gone)
    assert not addresses.confirmed(peer)
    r = c.post(f"/members/{gone.pk}/edit/", {"action": "mark_verified"}, follow=True)
    assert "Not marked" in r.content.decode()
    assert not addresses.confirmed(gone)


def test_a_class_link_window_vouches_only_for_the_address_joined_with(world):
    from allauth.account.models import EmailAddress

    from apps.accounts import addresses

    link = _link(world["off"], "class", required_domain="uni.example")
    Client().post(
        f"/join/{link.token}/form/", {**FORM, "email": "kid@uni.example", "category": "student"}
    )
    kid = User.objects.by_address("kid@uni.example").get()
    # Another person's address, typed in during the window, neither signs in nor holds the address.
    addresses.add(kid, "other@uni.example", actor=kid)
    assert addresses.sign_in_addresses(kid) == {"kid@uni.example"}
    assert not EmailAddress.objects.filter(email="other@uni.example").exists()
    addresses.remove(kid, "kid@uni.example", actor=kid)
    assert addresses.sign_in_addresses(kid) == set()
    # Once the window closes, the joined address no longer keeps its true owner out.
    addresses.add(kid, "kid@uni.example", actor=kid)
    kid.verification_deadline = timezone.now() - timedelta(hours=1)
    kid.save()
    owner = User.objects.create_user("kid@uni.example", "pw-Testing-123", groups=["member"])
    assert EmailAddress.objects.get(email="kid@uni.example").user == owner


def test_signing_in_by_joining_is_not_remembered_on_the_device(world):
    link = _link(world["off"], "class", required_domain="uni.example")
    c = Client()
    c.post(f"/join/{link.token}/form/", {**FORM, "email": "kid@uni.example", "category": "student"})
    assert "_auth_user_id" in c.session and c.session.get_expire_at_browser_close()


def test_a_revoked_link_stays_revoked(world):
    """The page promises a revoked link cannot be resumed; the server keeps the promise against
    a hand-made POST: no resume, no pause (a step towards resume), no extension."""
    link = _link(world["off"], "community", label="Gone")
    c = _as(world["off"])
    c.post(f"/me/entry-links/{link.pk}/", {"action": "revoke"})
    link.refresh_from_db()
    expires = link.expires_at
    for action in ("resume", "pause", "extend"):
        r = c.post(f"/me/entry-links/{link.pk}/", {"action": action}, follow=True)
        assert "is revoked; make a new link" in r.content.decode(), action
        link.refresh_from_db()
        assert link.state == EntryLink.State.REVOKED and link.expires_at == expires, action
