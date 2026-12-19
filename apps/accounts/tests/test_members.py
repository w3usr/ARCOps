"""The member directory and management pages (FR-6, FR-7, FR-13, §2.1 to §2.3) and the
placement of the sign-in address on acceptance."""

import re

import pytest
from django.contrib.auth.models import Group
from django.test import Client

from apps.accounts.models import Invitation, User
from apps.ops.models import ClubSetting

pytestmark = pytest.mark.django_db


@pytest.fixture
def people():
    ClubSetting.objects.update_or_create(
        key="member_categories",
        defaults={"value": [{"key": "student", "label": "Student", "email_domain": "uni.example"}]},
    )
    ClubSetting.objects.update_or_create(
        key="club_positions", defaults={"value": [{"key": "president", "label": "President"}]}
    )

    def mk(email, lvl, **kw):
        return User.objects.create_user(
            email,
            "pw-Testing-123",
            groups=[] if lvl == "sysadmin" else [lvl],
            is_superuser=lvl == "sysadmin",
            **kw,
        )

    return {
        "sys": mk("root@uni.example", "sysadmin", first_name="Sys", last_name="Admin"),
        "off": mk("off@uni.example", "officer", first_name="Ann", last_name="Officer"),
        "mem": mk(
            "mem@home.example",
            "member",
            first_name="Mo",
            last_name="Member",
            callsign="N0MEM",
            category="student",
        ),
    }


def _as(user, view="sysadmin"):
    c = Client()
    c.force_login(user)
    if user.is_superuser:
        session = c.session  # the level a sysadmin's session acts at
        session["acting_view"] = view
        session.save()
    return c


def test_a_member_finds_others_only_by_what_they_see_of_them(people):
    """FR-67: a member sees "Ann O." and "Bob", so a search for the surname
    or for the first name behind a preferred one finds nobody for them; an officer finds both."""
    User.objects.create_user(
        "rob@uni.example",
        "pw-Testing-123",
        groups=["member"],
        first_name="Robert",
        preferred_name="Bob",
        last_name="Quillfeather",
    )

    def found(user, q):
        body = _as(user).get(f"/members/?q={q}").content.decode()
        return re.search(r"<tbody>(.*?)</tbody>", body, re.S).group(1)

    mem, off = people["mem"], people["off"]
    assert "Ann" not in found(mem, "Officer") and "Bob" not in found(mem, "Quillf")
    assert "Bob" not in found(mem, "Robert")
    assert "Ann" in found(mem, "ann") and "Bob" in found(mem, "bob") and "Mo" in found(mem, "n0mem")
    assert "Ann" in found(off, "Officer") and "Quillfeather" in found(off, "Robert")


def test_members_see_short_names_and_officers_see_everything(people):
    """Everyone gets the same table; a member gets fewer columns in it.

    What a member may see is unchanged from when this was a list of cards: a first name and a
    last initial, or a callsign, and no addresses (FR-67).
    """
    body = _as(people["mem"]).get("/members/").content.decode()
    rows = re.search(r"<tbody>(.*?)</tbody>", body, re.S).group(1)
    assert "<table" in body, "a member reads the same shape of page as an officer"
    assert "Ann" in rows and "Officer" not in rows, "a last name is an initial to a member"
    assert "@" not in rows  # no addresses for members (FR-67)
    for withheld in ("Category", "Permission level", "Email", "Phone", "First", "Preferred"):
        assert f'data-label="{withheld}"' not in rows, f"{withheld} is an officer's column"
    # Last is a column at every level, holding the initial for a member so the
    # roster sorts by surname; the surname itself is still an officer's.
    assert 'data-label="Last">O.' in rows and "Officer" not in rows

    from apps.accounts import addresses

    addresses.add(people["mem"], "mo@uni.example", confirmed=True)
    body = _as(people["off"]).get("/members/").content.decode()
    # one Name link, the club's name and the surname
    assert '<th scope="row" data-label="Name"><a' in body and ">Mo Member</a>" in body
    # every address an officer may write to, not one of them chosen for them
    assert "mem@home.example" in body and "mo@uni.example" in body
    assert _as(people["mem"]).get(f"/members/{people['off'].pk}/edit/").status_code == 404


def test_a_sysadmin_sets_what_another_account_may_do(people):
    c, mem = _as(people["sys"]), people["mem"]
    c.post(
        f"/members/{mem.pk}/edit/",
        {
            "action": "save",
            "first_name": "Mo",
            "middle_name": "",
            "last_name": "Member",
            "callsign": "n0mem",
            "category": "student",
            "club_positions": ["president"],
            "groups": [Group.objects.get(name="officer").pk],
            "under_18": "",
        },
    )
    mem.refresh_from_db()
    assert (mem.in_group("officer"), mem.club_positions, mem.callsign) == (
        True,
        ["president"],
        "N0MEM",
    )
    assert mem.may("manage_events") and not mem.may("approve_agreements")


def test_nobody_changes_their_own_access(people):
    """Your own access is yours to change only if you hold everything anyway.

    An account that holds "decide which groups an account is in" through a group could once
    lock everyone out in a single save of its own page; now it cannot edit its own groups at
    all, because an account is never a proper subset of itself.
    """
    from django.contrib.auth.models import Permission

    from apps.ops.capabilities import APP_LABEL

    trusted = Group.objects.create(name="trusted")
    trusted.permissions.set(
        Permission.objects.filter(
            content_type__app_label=APP_LABEL,
            codename__in=["assign_groups", "view_member_records", "edit_member_privileges"],
        )
    )
    keeper = User.objects.create_user(
        "keeper@example.org",
        "pw-Testing-123",
        first_name="Kee",
        last_name="Per",
        groups=["trusted"],
    )
    fields = {
        "action": "save",
        "first_name": "Kee",
        "middle_name": "",
        "last_name": "Per",
        "callsign": "",
        "category": "",
        "club_positions": [],
        "under_18": "",
    }
    c = _as(keeper)
    assert 'name="groups"' not in c.get(f"/members/{keeper.pk}/edit/").content.decode()
    c.post(
        f"/members/{keeper.pk}/edit/",
        {**fields, "groups": [Group.objects.get(name="member").pk]},
    )
    keeper.refresh_from_db()
    assert keeper.in_group("trusted"), "a forged field changes nothing"

    # a sysadmin may do it to them, because a sysadmin still holds it
    c = _as(people["sys"])
    c.post(
        f"/members/{keeper.pk}/edit/",
        {**fields, "groups": [Group.objects.get(name="member").pk]},
    )
    keeper.refresh_from_db()
    assert not keeper.in_group("trusted")


def test_officer_says_who_is_a_member_but_not_who_holds_an_office(people):
    c, mem = _as(people["off"]), people["mem"]
    body = c.get(f"/members/{mem.pk}/edit/").content.decode()
    assert 'name="club_positions"' not in body, "the position is the advisor's"
    assert 'name="groups"' in body and "Club Officer" not in body  # members and below (§2.3)
    assert 'name="is_superuser"' not in body
    assert "temporary password" not in body.lower()
    c.post(f"/members/{mem.pk}/edit/", {"action": "save", "club_positions": ["president"]})
    mem.refresh_from_db()
    assert mem.club_positions == [], "a forged position is ignored: the field is not on the form"

    advisor = User.objects.create_user(
        "adv@example.org", "pw-Testing-123", groups=["advisor"], first_name="Ada", last_name="Visor"
    )
    # An advisor's form now carries the names and the category too, and a form
    # posted without them would fail validation rather than save the position.
    _as(advisor).post(
        f"/members/{mem.pk}/edit/",
        {
            "action": "save",
            "first_name": mem.first_name,
            "last_name": mem.last_name,
            "category": mem.category,
            "club_positions": ["president"],
            "groups": Group.objects.get(name="member").pk,
        },
    )
    mem.refresh_from_db()
    assert mem.club_positions == ["president"]
    # A forged privilege change is ignored: the field is not on an officer's form.
    c.post(
        f"/members/{mem.pk}/edit/",
        {"action": "save", "club_positions": [], "groups": [Group.objects.get(name="member").pk]},
    )
    mem.refresh_from_db()
    assert mem.in_group("member")
    assert c.post(f"/members/{mem.pk}/edit/", {"action": "temporary_password"}).status_code == 404


def test_temporary_password_shown_once_and_access_removed_and_restored(people):
    c, mem = _as(people["sys"]), people["mem"]
    r = c.post(f"/members/{mem.pk}/edit/", {"action": "temporary_password"})
    assert "no-store" in r["Cache-Control"]  # never kept for the back button on a shared computer
    body = r.content.decode()
    shown = re.search(r'<code id="tpv">([^<]+)</code>', body).group(1)
    mem.refresh_from_db()
    assert mem.password_is_temporary and mem.check_password(shown)
    assert shown not in c.get(f"/members/{mem.pk}/edit/").content.decode()
    c.post(f"/members/{mem.pk}/edit/", {"action": "close", "reason": "graduated"})
    mem.refresh_from_db()
    assert not mem.has_access
    c.post(f"/members/{mem.pk}/edit/", {"action": "reopen"})
    mem.refresh_from_db()
    assert mem.in_group("member")


def test_a_second_invitation_withdraws_the_first(people):
    """Nobody holds two live links to the same account.

    Pressing Create invitation again used to leave several working links and several emails in
    one inbox; revoking any one of them withdrew nothing.
    """
    c = _as(people["off"])
    for _ in range(3):
        c.post("/me/invitations/", {"email": "new@uni.example", "category": "student"})

    live = Invitation.objects.filter(email="new@uni.example", state="created")
    assert live.count() == 1, "only the newest invitation may still work"
    assert Invitation.objects.filter(email="new@uni.example", state="revoked").count() == 2

    # the two that were replaced are refused, and the survivor opens the form
    for dead in Invitation.objects.filter(email="new@uni.example", state="revoked"):
        assert Client().get(f"/me/invite/{dead.token}/").status_code == 410
    assert Client().get(f"/me/invite/{live.get().token}/").status_code == 200


def test_the_page_says_when_it_withdrew_an_earlier_invitation(people):
    c = _as(people["off"])
    c.post("/me/invitations/", {"email": "twice@uni.example", "category": "student"})
    body = c.post(
        "/me/invitations/", {"email": "twice@uni.example", "category": "student"}, follow=True
    ).content.decode()
    assert "1 earlier invitation to that address was withdrawn" in body


def test_an_invitation_to_somebody_else_is_left_alone(people):
    """Superseding matches on the address, not on the act of inviting."""
    c = _as(people["off"])
    c.post("/me/invitations/", {"email": "first@uni.example", "category": "student"})
    c.post("/me/invitations/", {"email": "second@uni.example", "category": "student"})
    assert Invitation.objects.filter(state="created").count() == 2


def test_a_minor_without_an_address_is_matched_by_their_guardian(people):
    """A minor may hold no address of their own, so the guardian's is what identifies them."""
    c = _as(people["off"])
    for _ in range(2):
        c.post(
            "/me/invitations/",
            {
                "email": "",
                "category": "student",
                "is_minor": "on",
                "guardian_email": "parent@uni.example",
            },
        )
    assert (
        Invitation.objects.filter(guardian_email="parent@uni.example", state="created").count() == 1
    )
    assert (
        Invitation.objects.filter(guardian_email="parent@uni.example", state="revoked").count() == 1
    )


def test_invitation_reissue_and_acceptance_places_the_sign_in_address(people):
    c = _as(people["off"])
    c.post("/me/invitations/", {"email": "new@uni.example", "category": "student"})
    inv = Invitation.objects.get(email="new@uni.example")
    body = c.post(f"/me/invitations/{inv.pk}/", {"action": "reissue"}).content.decode()
    inv.refresh_from_db()
    assert inv.state == "revoked" and "/me/invite/" in body
    new = Invitation.objects.get(email="new@uni.example", state="created")
    Client().post(
        f"/me/invite/{new.token}/",
        {
            "first_name": "New",
            "middle_name": "",
            "last_name": "Person",
            "preferred_name": "",
            "callsign": "",
            "cell_phone": "",
            "password1": "a-Long-Password-77!",
            "password2": "a-Long-Password-77!",
            "consent": "on",
        },
    )
    u = User.objects.by_address("new@uni.example").get()
    row = u.addresses.get(address="new@uni.example")
    assert row.kind == "institution" and row.confirmed and u.addresses.count() == 1
    # An address outside the institution's domain is a personal one.
    c.post("/me/invitations/", {"email": "other@home.example", "category": "student"})
    inv2 = Invitation.objects.get(email="other@home.example")
    Client().post(
        f"/me/invite/{inv2.token}/",
        {
            "first_name": "O",
            "middle_name": "",
            "last_name": "P",
            "preferred_name": "",
            "callsign": "",
            "cell_phone": "",
            "password1": "a-Long-Password-77!",
            "password2": "a-Long-Password-77!",
            "consent": "on",
        },
    )
    u2 = User.objects.by_address("other@home.example").get()
    assert u2.addresses.get(address="other@home.example").kind == "personal"


def test_sysadmin_edits_every_field_and_the_change_is_audited(people):
    """A sysadmin edits every field. Addresses have their own controls, so
    the form holds the rest of the account."""
    from apps.ops.models import AuditLog

    s, m = people["sys"], people["mem"]
    c = _as(s)
    body = c.get(f"/members/{m.pk}/edit/").content.decode()
    for label in ("Mobile number", "Graduation year", "Category", "Permission level"):
        assert label in body
    assert "Sign-in email" not in body  # every confirmed address signs in; none of them is special
    data = {
        "action": "save",
        "first_name": m.first_name,
        "last_name": m.last_name,
        "category": m.category,
        "groups": [g.pk for g in m.groups.all()],
        "cell_phone": "555-0199",
        "student_level": "undergraduate",
        "graduation_year": "2028",
    }
    r = c.post(f"/members/{m.pk}/edit/", data)
    assert r.status_code in (200, 302)
    m.refresh_from_db()
    assert m.cell_phone == "555-0199" and m.graduation_year == 2028
    row = AuditLog.objects.filter(action="member.edited").latest("at")
    assert "cell_phone" in row.after

    # and the addresses are changed from the same page, through their own controls
    c.post(f"/members/{m.pk}/edit/", {"action": "address_add", "address": "Moved@example.org"})
    assert m.addresses.filter(address="moved@example.org").exists()
    r = c.post(
        f"/members/{m.pk}/edit/",
        {"action": "address_confirm", "address": s.email},
        follow=True,
    )
    assert b"not on the account" in r.content  # a sysadmin cannot hand over someone else's


def test_a_sysadmin_looks_a_callsign_up_in_the_fcc_table(people):
    """A button that re-reads the local FCC table for a member's callsign.

    It is the sysadmin's, not any officer's: the nightly import refreshes every licensed member
    anyway.
    """
    from apps.credentials.models import LicenseRecord, UlsLicense
    from apps.ops.models import AuditLog

    m = people["mem"]
    m.callsign = "N0LOOK"
    m.save()
    UlsLicense.objects.create(
        callsign="N0LOOK",
        first_name="Mo",
        last_name="Member",
        operator_class="General",
        status="active",
    )
    c = _as(people["sys"])
    assert b"Look this callsign up now" in c.get(f"/members/{m.pk}/edit/").content
    r = c.post(f"/members/{m.pk}/edit/", {"action": "license_lookup"}, follow=True)
    assert r.status_code == 200 and b"N0LOOK: General, active" in r.content
    assert LicenseRecord.objects.get(user=m).operator_class == "General"
    assert AuditLog.objects.filter(action="license.looked_up").exists()
    # a callsign the table does not know says so rather than inventing a class
    m.callsign = "N0NONE"
    m.save()
    r = c.post(f"/members/{m.pk}/edit/", {"action": "license_lookup"}, follow=True)
    assert b"not in the local FCC table" in r.content


def test_student_fields_are_cleared_when_the_category_is_not_student(people):
    """They are hidden on the page while the category is anything else; the server makes it true."""
    from apps.ops.models import ClubSetting

    ClubSetting.objects.update_or_create(
        key="member_categories",
        defaults={
            "value": [
                {"key": "student", "label": "Student"},
                {"key": "faculty", "label": "Faculty"},
            ]
        },
    )
    s, m = people["sys"], people["mem"]
    m.category, m.student_level, m.graduation_year = "student", "undergraduate", 2028
    m.save()
    c = _as(s)
    body = c.get(f"/members/{m.pk}/edit/").content.decode()
    assert 'data-reveal-when="#id_category" data-reveal-value="student"' in body
    c.post(
        f"/members/{m.pk}/edit/",
        {
            "action": "save",
            "first_name": m.first_name,
            "last_name": m.last_name,
            "category": "faculty",
            "groups": [g.pk for g in m.groups.all()],
            "email": m.email,
            "student_level": "undergraduate",
            "graduation_year": "2028",
        },
    )
    m.refresh_from_db()
    assert m.category == "faculty" and m.student_level == "" and m.graduation_year is None


def test_only_a_sysadmin_forces_a_callsign_lookup(people):
    """Only a sysadmin forces a callsign lookup.

    The nightly import refreshes every licensed member, so the button is for impatience rather
    than for correctness, and it is the sysadmin's.
    """
    off, mem = people["off"], people["mem"]
    body = _as(off).get(f"/members/{mem.pk}/edit/").content.decode()
    assert "refreshed from the FCC's own file overnight" in body, "the page says the import does it"
    assert "license_lookup" not in body
    assert (
        _as(off).post(f"/members/{mem.pk}/edit/", {"action": "license_lookup"}).status_code == 404
    )

    c = _as(people["sys"])
    assert "license_lookup" in c.get(f"/members/{mem.pk}/edit/").content.decode()


def test_a_level_changed_on_the_member_page_is_audited_as_groups_changed(people):
    """The plan and FR-92 name the record of an account's groups changing: a level chosen on the
    member's page wrote member.edited instead."""
    from django.contrib.auth.models import Group

    from apps.ops.models import AuditLog

    s, m = people["sys"], people["mem"]
    data = {
        "action": "save",
        "first_name": m.first_name,
        "last_name": m.last_name,
        "category": m.category,
        "groups": Group.objects.get(name="officer").pk,
        "cell_phone": "555-0142",
    }
    _as(s).post(f"/members/{m.pk}/edit/", data)
    assert list(m.groups.values_list("name", flat=True)) == ["officer"]
    row = AuditLog.objects.get(action="groups.changed", subject_id=str(m.pk))
    assert row.before == {"groups": ["member"]} and row.after == {"groups": ["officer"]}
    edited = AuditLog.objects.get(action="member.edited", subject_id=str(m.pk))
    assert "groups" not in edited.after and "cell_phone" in edited.after


def test_whoever_may_confirm_an_address_finds_who_still_needs_one_proved(people):
    """FR-27 holds up station and computer access until an institution address is proved; the
    people who can prove one by hand (FR-126) can list who is waiting."""
    from apps.accounts import addresses

    def listed(user, picked):
        body = _as(user).get(f"/members/?institution={picked}").content.decode()
        return body.split("<tbody")[1]

    addresses.add(people["off"], "ann@uni.example", confirmed=True, proof="mailbox")
    addresses.add(people["mem"], "mo@uni.example", confirmed=True, proof="vouched")
    waiting = listed(people["off"], "unproved")
    assert "N0MEM" in waiting and "ann@uni.example" not in waiting
    assert "ann@uni.example" in listed(people["off"], "proved")

    addresses.mark_confirmed(people["mem"], "mo@uni.example", people["off"])
    assert "N0MEM" not in listed(people["off"], "unproved")

    # A member neither sees the filter nor narrows by it.
    body = _as(people["mem"]).get("/members/?institution=unproved").content.decode()
    assert 'name="institution"' not in body and "Not proved" not in body
    assert 'name="institution"' in _as(people["off"]).get("/members/").content.decode()


def _advisor_who_may_issue(email="adv@uni.example"):
    """An advisor whose level carries the one-time password (a club's choice)."""
    from django.contrib.auth.models import Permission

    from apps.ops.capabilities import APP_LABEL

    Group.objects.get(name="advisor").permissions.add(
        Permission.objects.get(
            content_type__app_label=APP_LABEL, codename="issue_temporary_password"
        )
    )
    return User.objects.create_user(
        email, "pw-Testing-123", groups=["advisor"], first_name="Ada", last_name="Visor"
    )


def test_an_advisor_given_it_issues_a_temporary_password_below_their_level(people):
    adv = _advisor_who_may_issue()
    c = _as(adv)
    for who in (people["mem"], people["off"]):
        page = c.get(f"/members/{who.pk}/edit/").content.decode()
        assert "Issue a temporary password" in page, who
        body = c.post(f"/members/{who.pk}/edit/", {"action": "temporary_password"}).content.decode()
        shown = re.search(r'<code id="tpv">([^<]+)</code>', body).group(1)
        who.refresh_from_db()
        assert who.password_is_temporary and who.check_password(shown)


def test_an_advisor_cannot_take_over_a_peer_or_a_sysadmin_with_one(people):
    """A temporary password signs in as the account: from a level no higher than the account's
    own it would be a way up (as may_set_access guards the groups)."""
    adv = _advisor_who_may_issue()
    peer = User.objects.create_user(
        "adv2@uni.example", "pw-Testing-123", groups=["advisor"], first_name="Bo", last_name="Peer"
    )
    c = _as(adv)
    for who in (peer, people["sys"]):
        before = User.objects.get(pk=who.pk).password
        page = c.get(f"/members/{who.pk}/edit/")
        assert page.status_code == 404 or "Issue a temporary password" not in page.content.decode()
        c.post(f"/members/{who.pk}/edit/", {"action": "temporary_password"})
        who.refresh_from_db()
        assert who.password == before and not who.password_is_temporary, who


def test_an_advisor_changes_nothing_on_a_sysadmins_account(people):
    """Edit member privileges is bounded like the groups: a sysadmin's account is a sysadmin's
    to change. Without the bound an advisor could retype a sysadmin's callsign or take off their
    retention, and the page offered Close for an account the server would refuse to close."""
    from apps.accounts.account import editable_fields

    adv = User.objects.create_user(
        "adv@uni.example", "pw-Testing-123", groups=["advisor"], first_name="Al", last_name="Vise"
    )
    s = people["sys"]
    s.callsign, s.legal_hold = "N0SYS", True
    s.save()
    assert set(editable_fields(adv, s)).isdisjoint(
        {"callsign", "first_name", "preferred_name", "category", "legal_hold", "student_level"}
    )
    c = _as(adv)
    page = c.get(f"/members/{s.pk}/edit/").content.decode()
    assert "Close this account" not in page
    c.post(
        f"/members/{s.pk}/edit/",
        {"action": "save", "callsign": "N0EVIL", "first_name": "X", "last_name": "Y"},
    )
    s.refresh_from_db()
    assert s.callsign == "N0SYS" and s.legal_hold and s.first_name == "Sys"
    # a member is still theirs to edit
    assert "legal_hold" in editable_fields(adv, people["mem"])


def test_a_level_that_edits_member_details_without_appointing_still_edits_them(people):
    """Edit member privileges stands on its own: a club's level that holds it, and not the right
    to appoint levels, still edits the details of an account below it, never one above."""
    from django.contrib.auth.models import Permission

    from apps.accounts.account import editable_fields
    from apps.ops.capabilities import APP_LABEL

    registrars = Group.objects.create(name="registrars")  # a member's, and the two
    registrars.permissions.set(
        Permission.objects.filter(
            content_type__app_label=APP_LABEL,
            codename__in=["view_member_records", "edit_member_privileges"],
        )
        | Group.objects.get(name="member").permissions.all()
    )
    reg = User.objects.create_user(
        "reg@example.org", "pw-Testing-123", groups=["registrars"], first_name="Reg"
    )
    assert {"category", "legal_hold"} <= set(editable_fields(reg, people["mem"]))
    assert "category" not in editable_fields(reg, people["sys"])
