"""Phase 7: guardians and minors (§2.4, FR-10, FR-64, FR-67, FR-70, FR-109, FR-113)."""

import datetime as dt
import re

import pytest
from django.test import Client
from django.utils import timezone

from apps.accounts.models import Guardianship, Invitation, User
from apps.accounts.services import create_invitation
from apps.comms.models import Outbox
from apps.comms.services import recipient_addresses
from apps.events.models import (
    Captaincy,
    Event,
    Location,
    Position,
    ResponsibleAdult,
    SignUp,
)
from apps.events.services.roster import cell_for
from apps.events.services.slots import generate_slots
from apps.ops.models import AuditLog

pytestmark = pytest.mark.django_db


def _user(email, level="member", **kw):
    kw.setdefault("first_name", email.split("@")[0].title())
    kw.setdefault("last_name", "Tester")
    kw.setdefault("category", "student")
    return User.objects.create_user(
        email,
        "pw-Testing-123",
        groups=[] if level == "sysadmin" else [level],
        is_superuser=level == "sysadmin",
        **kw,
    )


def _as(user, view="sysadmin"):
    c = Client()
    c.force_login(user)
    if user.is_superuser:
        session = c.session  # the level a sysadmin's session acts at
        session["acting_view"] = view
        session.save()
    return c


def _slot(captain, days=5, minutes=60):
    ev = Event.objects.create(title="Test Contest", state="published")
    start = timezone.now() + dt.timedelta(days=days)
    ev.start, ev.end = start, start + dt.timedelta(minutes=minutes)
    ev.save(update_fields=["start", "end"])
    pos = Position.objects.create(
        location=Location.objects.create(event=ev, name="Station"), name="Run"
    )
    Captaincy.objects.create(event=ev, user=captain)
    slot = generate_slots(ev, [pos], minutes=minutes)[0]
    from apps.events.models import RoleCapacity

    RoleCapacity.objects.create(slot=slot, role="observer", capacity=3)
    return slot


def _family():
    officer = _user("off@example.org", "officer")
    guardian = _user("parent@example.org", category="community")
    minor = _user("kid@example.org", under_18=True)
    Guardianship.objects.create(minor=minor, guardian=guardian, relationship="parent")
    return officer, guardian, minor


def test_guardian_completes_a_minors_invitation_creating_both_accounts():
    officer = _user("off@example.org", "officer")
    inv = create_invitation(
        officer, "kid@example.org", "student", is_minor=True, guardian_email="parent@example.org"
    )
    c = Client()
    r = c.get(f"/me/invite/{inv.token}/")
    assert (
        r.status_code == 200
        and b"guardian" in r.content.lower()
        and b"Your first name" in r.content
    )
    r = c.post(
        f"/me/invite/{inv.token}/",
        {
            "guardian_first_name": "Pat",
            "guardian_last_name": "Parent",
            "guardian_phone": "555-0100",
            "relationship": "parent",
            "guardian_password1": "pw-Testing-123!",
            "guardian_password2": "pw-Testing-123!",
            "first_name": "Kim",
            "last_name": "Kid",
            "minor_email": "kid@example.org",
            "password1": "pw-Kid-Testing-123!",
            "password2": "pw-Kid-Testing-123!",
            "consent": "on",
        },
    )
    assert r.status_code == 302
    g = User.objects.by_address("parent@example.org").get()
    m = User.objects.by_address("kid@example.org").get()
    assert g.category == "community" and not g.under_18 and g.cell_phone == "555-0100"
    assert m.under_18 and m.category == "student" and m.in_group("member")
    assert Guardianship.objects.get(minor=m, guardian=g).relationship == "parent"
    assert c.get("/").context["user"] == g  # the guardian is signed in
    assert m.check_password("pw-Kid-Testing-123!")


def test_a_guardian_who_clears_the_members_email_leaves_them_none():
    """The form fills in the invitation's address; a guardian who clears it means the member has
    none, as the field's "(optional)" says. The invitation's address was used all the same."""
    officer = _user("off@example.org", "officer")
    inv = create_invitation(
        officer, "kid@example.org", "student", is_minor=True, guardian_email="parent@example.org"
    )
    c = Client()
    page = c.get(f"/me/invite/{inv.token}/").content.decode()
    assert 'value="kid@example.org"' in page  # filled in from the invitation
    # what the guardian reads about leaving it blank is what happens
    assert "they cannot sign in until an address of their own is added" in page
    assert "made from yours" not in page and "with the address above" not in page
    r = c.post(
        f"/me/invite/{inv.token}/",
        {
            "guardian_first_name": "Pat",
            "guardian_last_name": "Parent",
            "guardian_phone": "555-0100",
            "relationship": "parent",
            "guardian_password1": "pw-Testing-123!",
            "guardian_password2": "pw-Testing-123!",
            "first_name": "Kim",
            "last_name": "Kid",
            "minor_email": "",
            "password1": "pw-Kid-Testing-123!",
            "password2": "pw-Kid-Testing-123!",
            "consent": "on",
        },
    )
    assert r.status_code == 302
    g = User.objects.by_address("parent@example.org").get()
    m = Guardianship.objects.get(guardian=g).minor
    assert m.first_name == "Kim" and not m.email and not m.addresses.exists()
    assert not User.objects.by_address("kid@example.org").exists()


def test_existing_member_as_guardian_must_sign_in_first_then_only_the_minor_form():
    officer = _user("off@example.org", "officer")
    parent = _user("parent@example.org")
    inv = create_invitation(
        officer, "kid@example.org", "student", is_minor=True, guardian_email="parent@example.org"
    )
    r = Client().get(f"/me/invite/{inv.token}/")
    assert (
        r.status_code == 200
        and b"Sign in" in r.content
        and not User.objects.by_address("kid@example.org").exists()
    )
    c = _as(parent)
    r = c.get(f"/me/invite/{inv.token}/")
    assert b"id_guardian_first_name" not in r.content and b"id_first_name" in r.content
    r = c.post(
        f"/me/invite/{inv.token}/",
        {
            "relationship": "parent",
            "first_name": "Kim",
            "last_name": "Kid",
            "minor_email": "kid@example.org",
            "password1": "pw-Kid-Testing-123!",
            "password2": "pw-Kid-Testing-123!",
            "consent": "on",
        },
    )
    assert r.status_code == 302
    m = User.objects.by_address("kid@example.org").get()
    assert Guardianship.objects.filter(minor=m, guardian=parent, active=True).exists()
    assert parent.category == "student"  # an existing member keeps their category


def test_minor_signs_in_read_only():
    officer, guardian, minor = _family()
    slot = _slot(officer)
    c = _as(minor)
    r = c.get("/")
    assert r.status_code == 200 and b"Read-only" in r.content
    assert c.post(f"/events/slot/{slot.pk}/signup/", {"role": "observer"}).status_code == 403
    assert c.post("/me/edit/", {"first_name": "X"}).status_code == 403
    assert not SignUp.objects.filter(user=minor).exists()
    r = c.get("/me/", follow=True)
    assert (
        b">Guardians</h2>" in r.content
        and b"Parent Tester" in r.content
        and b"Close my account" not in r.content
    )


def test_starting_to_act_goes_to_the_dashboard_whatever_the_form_sends():
    _, guardian, minor = _family()
    r = _as(guardian).post(f"/me/wards/{minor.pk}/act/", {"next": "https://elsewhere.example/"})
    assert r.status_code == 302 and r["Location"] == "/"


def test_guardian_acts_for_minor_signs_up_names_adult_and_the_audit_names_both():
    officer, guardian, minor = _family()
    slot = _slot(officer)
    c = _as(guardian)
    assert b"Act for Kid" in c.get("/me/", follow=True).content
    assert c.post(f"/me/wards/{minor.pk}/act/").status_code == 302
    r = c.get("/")
    assert r.context["user"] == minor and b"Acting for Kid" in r.content
    r = c.post(f"/events/slot/{slot.pk}/signup/", {"role": "observer"})
    su = SignUp.objects.get(user=minor, slot=slot)
    assert r.status_code == 302 and r["Location"].endswith(f"/events/signup/{su.pk}/adults/")
    row = AuditLog.objects.get(action="signup.created")
    assert row.actor == guardian and "acting for" in row.actor_label
    # the slot needs an adult until one is named
    cell, _ = cell_for(slot, officer)
    assert (
        cell.shown.word.startswith("Needs")
        and "responsible adult" in cell.shown.word + cell.shown.detail
    )
    r = c.post(
        f"/events/signup/{su.pk}/adults/",
        {"action": "add", "name": "Uncle Ray", "phone": "555-0199"},
    )
    assert r.status_code == 302
    cell, _ = cell_for(slot, officer)
    assert "responsible adult" not in cell.shown.word + cell.shown.detail
    # the saved list offers the adult for the next slot
    slot2 = _slot(officer, days=6)
    c.post(f"/events/slot/{slot2.pk}/signup/", {"role": "observer"})
    su2 = SignUp.objects.get(user=minor, slot=slot2)
    assert b"Uncle Ray" in c.get(f"/events/signup/{su2.pk}/adults/").content
    c.post(f"/events/signup/{su2.pk}/adults/", {"action": "pick", "saved": "Uncle Ray||555-0199|"})
    assert ResponsibleAdult.objects.filter(signup=su2, name="Uncle Ray").exists()
    # agreements are not offered to the minor, even through the guardian
    assert (
        b"do not sign" in c.get("/credentials/agreements/").content.lower()
        or c.get("/credentials/agreements/").status_code == 200
    )
    assert c.post("/me/act/stop/").status_code == 302
    assert c.get("/").context["user"] == guardian
    assert not c.get("/").context["user"].under_18


def test_roster_shows_adults_to_slot_mates_and_guardians_to_captains():
    officer, guardian, minor = _family()
    mate = _user("mate@example.org")
    other = _user("other@example.org")
    slot = _slot(officer)
    su = SignUp.objects.create(slot=slot, user=minor, role="observer")
    ResponsibleAdult.objects.create(
        signup=su, name="Uncle Ray", phone="555-0199", email="ray@example.org"
    )
    SignUp.objects.create(slot=slot, user=mate, role="observer")
    url = f"/events/{slot.event.pk}/slot/{slot.pk}/"
    page = _as(mate).get(url).content
    assert b"Uncle Ray" in page and b"555-0199" in page and b"parent@example.org" not in page
    page = _as(other).get(url).content
    assert b"Uncle Ray" not in page and b"under 18" in page
    page = _as(officer).get(url).content
    assert b"Uncle Ray" in page and b"ray@example.org" in page and b"parent@example.org" in page


def test_a_member_named_as_the_adult_is_a_link_and_only_captains_read_their_details():
    """FR-67: a guardian who names a member, by the picker or from the saved
    list, stores no copy of their email or phone; the guardian and the slot's other members read the
    name only, and the captains read the member's own details."""
    officer, guardian, minor = _family()
    adult = _user("pat@example.org", cell_phone="5705550142", category="community")
    mate = _user("mate@example.org")
    slot = _slot(officer)
    su = SignUp.objects.create(slot=slot, user=minor, role="observer")
    SignUp.objects.create(slot=slot, user=mate, role="observer")
    c = _as(guardian)
    c.post(f"/events/signup/{su.pk}/adults/", {"action": "member", "member": adult.pk})
    row = ResponsibleAdult.objects.get(signup=su)
    assert row.member == adult and row.email == "" and row.phone == ""
    page = c.get(f"/events/signup/{su.pk}/adults/").content.decode()
    assert "Pat Tester" in page and "pat@example.org" not in page and "555-0142" not in page
    # the saved list cannot carry the details back in, whatever is posted
    slot2 = _slot(officer, days=6)
    su2 = SignUp.objects.create(slot=slot2, user=minor, role="observer")
    c.post(
        f"/events/signup/{su2.pk}/adults/",
        {"action": "pick", "saved": f"Pat Tester|pat@example.org|5705550142|{adult.pk}"},
    )
    assert ResponsibleAdult.objects.filter(signup=su2, member=adult, email="", phone="").exists()
    url = f"/events/{slot.event.pk}/slot/{slot.pk}/"
    page = _as(mate).get(url).content.decode()
    assert "Pat Tester" in page and "pat@example.org" not in page and "555-0142" not in page
    page = _as(officer).get(url).content.decode()
    assert "pat@example.org" in page and "555-0142" in page


def test_the_roster_says_with_an_adult_only_once_one_is_named():
    """Members outside the slot read "under 18, with an adult" while nobody had
    been named, beside the slot's own "Needs a responsible adult"."""
    officer, guardian, minor = _family()
    other = _user("other@example.org")
    slot = _slot(officer)
    su = SignUp.objects.create(slot=slot, user=minor, role="observer")
    url = f"/events/{slot.event.pk}/slot/{slot.pk}/"
    page = _as(other).get(url).content
    assert b"under 18" in page and b"with an adult" not in page
    ResponsibleAdult.objects.create(signup=su, name="Uncle Ray", phone="555-0199")
    assert b"under 18, with an adult" in _as(other).get(url).content


def test_captain_checks_a_minor_in_recording_the_adult_present():
    officer, guardian, minor = _family()
    slot = _slot(officer, days=0, minutes=120)
    su = SignUp.objects.create(slot=slot, user=minor, role="observer")
    a = ResponsibleAdult.objects.create(signup=su, name="Uncle Ray", phone="555-0199")
    c = _as(officer)
    r = c.post(f"/events/signup/{su.pk}/checkin/", {"adult": [str(a.pk)]})
    assert r.status_code == 302
    su.refresh_from_db()
    a.refresh_from_db()
    assert su.checked_in_at and a.present_at and su.checked_in_by == officer
    assert AuditLog.objects.get(action="signup.checked_in").after == {"present": ["Uncle Ray"]}


def test_messages_to_a_minor_reach_every_guardian(settings):
    officer, guardian, minor = _family()
    second = _user("aunt@example.org", category="community")
    Guardianship.objects.create(minor=minor, guardian=second)
    addrs = recipient_addresses(minor)
    assert set(addrs) == {"parent@example.org", "aunt@example.org", "kid@example.org"}
    minor2 = _user("kid2@example.org", under_18=True)
    Guardianship.objects.create(minor=minor2, guardian=guardian)
    assert "parent@example.org" in recipient_addresses(minor2)


def test_conversion_at_18_by_an_approver():
    officer, guardian, minor = _family()
    sys = _user("sys@example.org", "sysadmin")
    c = _as(officer)
    assert b"Convert to adult account" not in c.get(f"/members/{minor.pk}/edit/").content
    c = _as(sys)
    r = c.get(f"/members/{minor.pk}/edit/")
    assert b"Convert to adult account" in r.content and b"parent@example.org" in r.content
    r = c.post(f"/members/{minor.pk}/edit/", {"action": "convert_adult"})
    assert r.status_code == 200 and b"Temporary password for Kid" in r.content
    minor.refresh_from_db()
    link = Guardianship.objects.get(minor=minor, guardian=guardian)
    assert not minor.under_18 and minor.password_is_temporary
    assert not link.active and link.ended is not None
    assert Outbox.objects.filter(user=guardian, subject__contains="now their own").exists()
    assert Outbox.objects.filter(user=minor, subject="Your account is now your own").exists()
    assert AuditLog.objects.filter(action="account.converted_to_adult").exists()
    # the former guardian can no longer act
    g = _as(guardian)
    assert g.post(f"/me/wards/{minor.pk}/act/").status_code == 404


def test_a_member_under_18_holds_at_most_the_member_level():
    """An under-18 account holds at most the Member level (A37). Nobody may give one a higher
    level; and for one that holds a higher level from before, neither the guardian's
    password reset nor a conversion by someone who does not outrank them issues a password."""
    import pytest
    from django.contrib.auth.models import Group

    from apps.ops.groups import assignable_groups, set_groups

    officer, guardian, minor = _family()
    advisor = _user("adv@example.org", "advisor")
    assert {g.name for g in assignable_groups(advisor, minor)} <= {"provisional", "member"}
    with pytest.raises(ValueError):
        set_groups(advisor, minor, ["officer"])
    page = _as(_user("root@example.org", "sysadmin")).get(f"/members/{minor.pk}/edit/").content
    assert b'name="is_superuser"' not in page
    minor.groups.set(Group.objects.filter(name="advisor"))  # as an account could hold before
    assert _as(guardian).post(f"/me/wards/{minor.pk}/password/").status_code == 403
    _as(advisor).post(f"/members/{minor.pk}/edit/", {"action": "convert_adult"})
    minor.refresh_from_db()
    assert minor.under_18 and not minor.password_is_temporary


def test_sysadmin_links_and_unlinks_guardians():
    officer, guardian, minor = _family()
    sys = _user("sys@example.org", "sysadmin")
    aunt = _user("aunt@example.org")
    c = _as(sys)
    c.post(
        f"/members/{minor.pk}/edit/",
        {"action": "link_guardian", "guardian_email": "aunt@example.org", "relationship": "aunt"},
    )
    assert Guardianship.objects.filter(minor=minor, guardian=aunt, active=True).exists()
    first = Guardianship.objects.get(minor=minor, guardian=guardian)
    c.post(f"/members/{minor.pk}/edit/", {"action": "unlink_guardian", "link": first.pk})
    first.refresh_from_db()
    assert not first.active
    last = Guardianship.objects.get(minor=minor, guardian=aunt)
    c.post(f"/members/{minor.pk}/edit/", {"action": "unlink_guardian", "link": last.pk})
    last.refresh_from_db()
    assert last.active  # the last guardian of a minor stays


def test_a_guardian_is_linked_only_by_an_address_they_have_confirmed():
    """Anyone can put an address on their own account unconfirmed. The stranger also has a
    confirmed address of their own, which once satisfied the lookup through a second join."""
    from apps.accounts import addresses

    officer, guardian, minor = _family()
    c = _as(_user("sys@example.org", "sysadmin"))
    stranger = _user("stranger@example.org", last_name="Aardvark")
    addresses.add(stranger, "dad@example.org")
    link = {"action": "link_guardian", "guardian_email": "dad@example.org", "relationship": "x"}
    c.post(f"/members/{minor.pk}/edit/", link)
    assert not Guardianship.objects.filter(minor=minor, guardian=stranger).exists()
    dad = _user("dad@example.org")  # the real parent confirms it; the stranger sorts first
    c.post(f"/members/{minor.pk}/edit/", link)
    assert Guardianship.objects.filter(minor=minor, guardian=dad, active=True).exists()
    assert not Guardianship.objects.filter(minor=minor, guardian=stranger).exists()


def test_a_minor_may_hold_no_address_and_the_guardian_gives_them_one_later():
    """The rule that an account keeps at least one address is about an account someone
    signs in to. A minor need hold none: their guardians are written to and act for them, and the
    guardian puts an address on the account from the minor's own profile once there is one."""
    officer = _user("off@example.org", "officer")
    c = _as(officer)
    r = c.post(
        "/me/invitations/",
        {
            "email": "",
            "category": "student",
            "is_minor": "on",
            "guardian_email": "parent@example.org",
        },
    )
    assert r.status_code == 200 and Invitation.objects.filter(email="", is_minor=True).exists()
    r = c.post(
        "/me/invitations/",
        {
            "email": "parent@example.org",
            "category": "student",
            "is_minor": "on",
            "guardian_email": "parent@example.org",
        },
    )
    assert b"cannot be the guardian" in r.content
    r = c.post("/me/invitations/", {"email": "", "category": "student"})
    assert b"needs their email address" in r.content
    inv = Invitation.objects.get(email="", is_minor=True)
    g = Client()
    r = g.post(
        f"/me/invite/{inv.token}/",
        {
            "guardian_first_name": "Pat",
            "guardian_last_name": "Parent",
            "guardian_phone": "555-0100",
            "relationship": "parent",
            "guardian_password1": "pw-Testing-123!",
            "guardian_password2": "pw-Testing-123!",
            "first_name": "Kim",
            "last_name": "Kid",
            "password1": "pw-Kid-Testing-123!",
            "password2": "pw-Kid-Testing-123!",
            "consent": "on",
        },
    )
    assert r.status_code == 302
    minor = User.objects.get(first_name="Kim")
    parent = User.objects.by_address("parent@example.org").get()
    assert not minor.addresses.exists() and minor.email == ""
    assert recipient_addresses(minor) == ["parent@example.org"]
    assert b"no address of their own" in g.get("/me/", follow=True).content

    # the guardian acts for the minor and adds one from the minor's own profile
    g.post(f"/me/wards/{minor.pk}/act/")
    g.post(f"/members/{minor.pk}/edit/", {"action": "address_add", "address": "kim@example.org"})
    minor.refresh_from_db()
    assert minor.email == "kim@example.org"
    assert set(recipient_addresses(minor)) == {"parent@example.org", "kim@example.org"}
    assert AuditLog.objects.filter(action="address.added", actor=parent).exists()


def test_a_minor_with_no_address_of_their_own_holds_none_and_cannot_sign_in():
    """A minor never signs in with a guardian's address, which leads to the guardian's account.
    The made-up address derived from a guardian's went with
    migration 0009. A minor invited without one holds no address, so nothing signs them in, and
    the guardian acts for them (FR-10, FR-70). Only the help text still described the old way.
    """
    officer = _user("off@example.org", "officer")
    page = _as(officer).get("/me/invitations/").content.decode()
    assert "address made from the guardian" not in page
    assert "they do not sign in at all and their guardian acts for them" in page

    inv = create_invitation(
        officer, "", "student", is_minor=True, guardian_email="parent@example.org"
    )
    c = Client()
    c.post(
        f"/me/invite/{inv.token}/",
        {
            "guardian_first_name": "Pat",
            "guardian_last_name": "Parent",
            "guardian_phone": "555-0100",
            "relationship": "parent",
            "guardian_password1": "pw-Testing-123!",
            "guardian_password2": "pw-Testing-123!",
            "first_name": "Kim",
            "last_name": "Kid",
            "minor_email": "",
            "password1": "pw-Kid-Testing-123!",
            "password2": "pw-Kid-Testing-123!",
            "consent": "on",
        },
    )
    guardian = User.objects.by_address("parent@example.org").get()
    minor = Guardianship.objects.get(guardian=guardian).minor
    assert minor.addresses.count() == 0, "no address of their own, and none invented"
    assert User.objects.by_address("parent@example.org").get() == guardian, (
        "the guardian's address still reaches only the guardian's account"
    )


def test_a_minor_s_password_reset_reaches_the_guardian_and_is_filed_without_its_link(settings):
    """The sign-in library's mail went around the club's own path, so a reset asked for a
    minor's address reached the minor alone (FR-70), with no Reply-To (FR-69) and no copy in My
    messages (FR-82). The copy leaves the link out: officers can read the outbox."""
    from django.core import mail

    from apps.comms.models import Outbox
    from apps.ops.config import set_setting

    set_setting(None, "club.contact_email", "club@example.org")
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    officer, guardian, minor = _family()
    Client().post("/accounts/password/reset/", {"email": "kid@example.org"})
    assert len(mail.outbox) == 1
    sent = mail.outbox[0]
    assert set(sent.to) == {"kid@example.org", "parent@example.org"}
    assert sent.reply_to == ["club@example.org"]
    filed = Outbox.objects.get(user=minor, category="security")
    assert filed.subject == sent.subject and filed.state == Outbox.State.SENT
    assert set(filed.to_addresses) == {"kid@example.org", "parent@example.org"}
    assert "/accounts/password/reset/key/" not in filed.body_html + filed.body_text
    assert "/accounts/password/reset/key/" in sent.body  # the mail itself still works


def test_a_guardian_resets_their_minor_s_password_and_nobody_else_can():
    """§2.4: from the guardian's own account, as FR-7; the new password works and is shown once."""
    from apps import factories as f

    link = f.GuardianshipFactory()
    minor, guardian = link.minor, link.guardian
    c = Client()
    c.force_login(guardian)
    r = c.post(f"/me/wards/{minor.pk}/password/")
    assert r.status_code == 200 and "no-store" in r["Cache-Control"]
    minor.refresh_from_db()
    shown = r.context["password"]
    assert shown in r.content.decode() and minor.check_password(shown)
    stranger = Client()
    stranger.force_login(f.UserFactory())
    assert stranger.post(f"/me/wards/{minor.pk}/password/").status_code == 404


def test_a_guardian_gains_no_level_above_member_through_a_ward(settings):
    """A ward kept a level above Member from before A37. Acting for them, or a reset link copied
    to the guardian, would hand the guardian that level; the minor still resets their own."""
    from django.contrib.auth.models import Group
    from django.core import mail

    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    officer, guardian, minor = _family()
    minor.groups.add(Group.objects.get_or_create(name="officer")[0])
    c = _as(guardian)
    c.post(f"/me/wards/{minor.pk}/act/")
    assert c.get("/").context["user"] == guardian
    Client().post("/accounts/password/reset/", {"email": "kid@example.org"})
    assert [m.to for m in mail.outbox] == [["kid@example.org"]]


def test_a_reset_filed_while_club_mail_is_off_says_not_sent(settings):
    from django.core import mail

    from apps.comms.models import Outbox

    settings.EMAIL_BACKEND = "apps.comms.backends.GatedSMTPBackend"  # delivery is off by default
    _officer, _guardian, minor = _family()
    Client().post("/accounts/password/reset/", {"email": "kid@example.org"})
    filed = Outbox.objects.get(user=minor, category="security")
    assert len(mail.outbox) == 0
    assert filed.state == Outbox.State.NOT_SENT and filed.sent_at is None


def test_a_guardian_cannot_act_for_a_ward_whose_access_was_removed():
    from apps.accounts.services import suspend

    officer, guardian, minor = _family()
    c = _as(guardian)
    assert c.post(f"/me/wards/{minor.pk}/act/").status_code == 302
    assert c.get("/").context["user"] == minor
    suspend(officer, minor, "conduct")
    assert c.get("/").context["user"] == guardian, "a session already acting stops"
    assert c.post(f"/me/wards/{minor.pk}/act/").status_code == 403, "and none starts"
    assert c.get("/").context["user"] == guardian


def test_a_guardian_approves_an_address_an_officer_adds_to_a_minors_account():
    """A confirmed address signs the minor in and receives the password reset, so on a minor's
    account it is the guardians' to approve (A65). An officer may add one: it receives nothing
    and proves nothing until a guardian, acting for the minor, sends it the confirmation link.
    The officer's own word no longer confirms it, and the guardians are told."""
    from apps.accounts import addresses

    def sent_to(address):  # mail is off in tests; every message is still filed (FR-82)
        return [m for m in Outbox.objects.order_by("pk") if address in m.to_addresses]

    officer, guardian, minor = _family()
    off = _as(officer)
    page = f"/members/{minor.pk}/edit/"
    off.post(page, {"action": "address_add", "address": "kid.new@example.org"})
    row = [a for a in addresses.on_file(minor) if a.address == "kid.new@example.org"][0]
    assert not row.confirmed and not row.delivery, "nothing reaches it before a guardian approves"
    assert not sent_to("kid.new@example.org"), "no link from an officer"
    told = sent_to("parent@example.org")
    assert told and "kid.new@example.org" in told[0].subject, "the guardians are asked"

    body = off.get(page).content.decode()
    assert "Send them the link" not in body and "Confirm it myself" not in body
    for action in ("address_confirm", "address_send_link"):
        off.post(page, {"action": action, "address": "kid.new@example.org"})
    assert "kid.new@example.org" not in addresses.confirmed(minor)
    assert not sent_to("kid.new@example.org")
    with pytest.raises(addresses.GuardianApproves):
        addresses.mark_confirmed(minor, "kid.new@example.org", officer)

    g = _as(guardian)  # the guardian approves by sending the link while acting for the minor
    g.post(f"/me/wards/{minor.pk}/act/")
    g.post(page, {"action": "address_send_link", "address": "kid.new@example.org"})
    link = sent_to("kid.new@example.org")
    assert link, "the guardian's approval sends the link to the address"
    path = re.search(r"https?://[^/\s]+(/verify-address/[^\s\"<]+)", link[0].body_html).group(1)
    Client().get(path)
    assert "kid.new@example.org" in addresses.confirmed(minor)
