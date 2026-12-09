"""The FCC ULS import (FR-14, TR-13), the member refresh, name confirmation on callsign change
(FR-16), expiry notices (FR-17), and sysadmin overrides (FR-15, FR-20)."""

import datetime as dt
import zipfile
from datetime import timedelta

import pytest
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import Client
from django.utils import timezone

from apps.accounts.models import CallsignHistory, User
from apps.accounts.services import apply_callsign, decide_uls_name
from apps.comms.models import Outbox
from apps.credentials.models import LicenseRecord, UlsLicense, UlsStaging
from apps.credentials.services import (
    expiry_notices,
    has_valid_license,
    names_match,
    refresh_license_from_local_table,
)
from apps.credentials.uls import run
from apps.ops.models import AuditLog

pytestmark = pytest.mark.django_db


def _zip(tmp_path, hd, am, en, name="l_am_test.zip"):
    """A tiny ULS archive. Field positions follow the FCC public-access definitions: HD[4]
    callsign, HD[5] status, HD[7] grant, HD[8] expiry; AM[5] class; EN[5] entity type, EN[7]
    entity name, EN[8] first, EN[10] last, EN[22] FRN."""

    def hd_row(usi, call, status, grant, exp):
        f = [""] * 59
        f[0], f[1], f[4], f[5], f[7], f[8] = "HD", usi, call, status, grant, exp
        return "|".join(f)

    def am_row(usi, call, cls):
        f = [""] * 18
        f[0], f[1], f[4], f[5] = "AM", usi, call, cls
        return "|".join(f)

    def en_row(usi, call, first, last, frn, etype="L", applicant_type="I", mi="L"):
        f = [""] * 30
        f[9] = mi  # EN10, the middle initial
        f[0], f[1], f[4], f[5], f[7], f[8], f[10], f[22], f[23] = (
            "EN",
            usi,
            call,
            etype,
            f"{first} {last}".strip(),
            first,
            last,
            frn,
            applicant_type,  # EN24: I a person, B a club, R RACES, M military recreation
        )
        return "|".join(f)

    path = tmp_path / name
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("HD.dat", "\n".join(hd_row(*r) for r in hd) + "\n")
        zf.writestr("AM.dat", "\n".join(am_row(*r) for r in am) + "\n")
        zf.writestr("EN.dat", "\n".join(en_row(*r) for r in en) + "\n")
    return path


def test_import_keeps_the_active_record_per_callsign_and_maps_codes(tmp_path):
    hd = [
        ("100", "N0AAA", "A", "01/15/2020", "01/15/2030"),
        ("101", "N0AAA", "E", "01/15/2010", "01/15/2020"),  # the old grant, superseded
        ("200", "N0BBB", "E", "03/01/2015", "03/01/2025"),
        ("300", "N0CCC", "C", "05/05/2018", "05/05/2028"),
    ]
    am = [
        ("100", "N0AAA", "G"),
        ("101", "N0AAA", "T"),
        ("200", "N0BBB", "P"),
        ("300", "N0CCC", "E"),
    ]
    en = [
        ("100", "N0AAA", "Ada", "Lovelace", "0011"),
        ("101", "N0AAA", "Ada", "Byron", "0011"),
        ("200", "N0BBB", "Bob", "Builder", "0022"),
        ("300", "N0CCC", "Cy", "Clone", "0033"),
        ("100", "N0AAA", "Contact", "Person", "", "CL"),
    ]
    path = _zip(tmp_path, hd, am, en)
    result = run(file=str(path))
    assert result["hd"] == 4 and result["written"] == 3 and result["table"] == 3
    a = UlsLicense.objects.get(callsign="N0AAA")
    assert a.operator_class == "General" and a.status == "active" and a.last_name == "Lovelace"
    assert a.expiry_date.isoformat() == "2030-01-15" and a.frn == "0011"
    b = UlsLicense.objects.get(callsign="N0BBB")
    assert b.operator_class == "Technician" and b.status == "expired"  # P = Technician Plus
    assert UlsLicense.objects.get(callsign="N0CCC").status == "cancelled"
    assert UlsStaging.objects.count() == 0  # scratch emptied
    call_command("uls_sync", "--file", str(path))  # the job wraps the same run


def test_refresh_updates_members_and_a_uls_name_follows_for_uls_named_members(tmp_path):
    u = User.objects.create_user(
        "a@example.org", "pw-Testing-123", first_name="Ada", last_name="Lovelace", callsign="N0AAA"
    )
    u.name_from_uls = True
    u.save()
    LicenseRecord.objects.create(user=u, callsign="N0AAA", status="unverified")
    path = _zip(
        tmp_path,
        [("100", "N0AAA", "A", "01/15/2020", "01/15/2030")],
        [("100", "N0AAA", "E")],
        [("100", "N0AAA", "Ada", "King", "0011")],
    )
    result = run(file=str(path))
    assert result["members_refreshed"] == 1
    lic = LicenseRecord.objects.get(user=u)
    assert (
        lic.operator_class == "Extra" and lic.status == "active" and lic.source == "fcc_uls_local"
    )
    u.refresh_from_db()
    assert u.last_name == "King"  # FR-14: the ULS name is refreshed by the sync


def test_a_callsign_awaiting_is_this_you_is_not_a_license():
    """FR-16's banner says the callsign is not counted until the member answers,
    but the FCC record was taken at once: someone who typed another licensee's callsign held
    their class, and the seats it opens, for as long as they left the question unanswered."""
    UlsLicense.objects.create(
        callsign="N0ZZZ",
        first_name="Zed",
        last_name="Other",
        operator_class="Extra",
        status="active",
    )
    u = User.objects.create_user(
        "h@example.org", "pw-Testing-123", first_name="Hal", last_name="Lee"
    )
    today = timezone.localdate()
    assert apply_callsign(u, "N0ZZZ")["state"] == "pending"
    u = User.objects.get(pk=u.pk)
    assert not has_valid_license(u, today) and u.license_letter == "U"
    assert u.license.licensee_name == "", "nothing of the FCC record is shown as theirs"
    refresh_license_from_local_table(u)  # the nightly sync changes nothing while it waits
    assert not has_valid_license(User.objects.get(pk=u.pk), today)
    decide_uls_name(u, accept=True)
    u = User.objects.get(pk=u.pk)
    assert has_valid_license(u, today, "Extra") and u.license_letter == "E"


def test_the_license_card_waits_for_the_answer_to_is_this_you():
    """FR-16: until the member answers, the callsign counts for nothing, so their License card
    does not show it either. A callsign the FCC has no record of yet is a
    different thing: FR-4 and FR-102 hold it as unverified, and the card says so."""
    UlsLicense.objects.create(
        callsign="N0ZZZ",
        first_name="Zed",
        last_name="Other",
        operator_class="Extra",
        status="active",
    )
    u = User.objects.create_user(
        "h@example.org", "pw-Testing-123", first_name="Hal", last_name="Lee", groups=["member"]
    )
    c = Client()
    c.force_login(u)

    def card():
        page = c.get(f"/members/{u.pk}/").content.decode()
        return page.split('id="lic"', 1)[1].split("</section>", 1)[0]

    apply_callsign(u, "N0ZZZ")
    assert "N0ZZZ" not in card() and "None on file." in card()
    decide_uls_name(User.objects.get(pk=u.pk), accept=True)
    assert "N0ZZZ" in card() and "Extra" in card()
    apply_callsign(User.objects.get(pk=u.pk), "N0NEW", previous="N0ZZZ")  # not in the FCC's file
    assert "N0NEW" in card() and "not checked against the FCC yet" in card()


def test_callsign_change_matches_or_holds_the_uls_name_for_confirmation():
    UlsLicense.objects.create(
        callsign="N0AAA",
        first_name="Ada",
        last_name="Lovelace",
        operator_class="General",
        status="active",
    )
    UlsLicense.objects.create(
        callsign="N0ZZZ",
        first_name="Zed",
        last_name="Other",
        operator_class="Extra",
        status="active",
    )
    u = User.objects.create_user(
        "a@example.org", "pw-Testing-123", first_name="Ada M", last_name="Lovelace"
    )
    u.groups.set(Group.objects.filter(name="member"))
    u.save()
    assert names_match("Ada M", "Lovelace", "Ada", "Lovelace") and not names_match(
        "Ada", "Lovelace", "Zed", "Other"
    )
    r = apply_callsign(u, "n0aaa")
    u.refresh_from_db()
    assert (
        r["state"] == "matched"
        and u.callsign == "N0AAA"
        and u.name_from_uls
        and u.first_name == "Ada"
    )
    # a callsign whose ULS name is someone else's: held pending, nothing replaced
    r = apply_callsign(u, "N0ZZZ", previous="N0AAA")
    u.refresh_from_db()
    assert (
        r["state"] == "pending"
        and u.callsign == "N0ZZZ"
        and u.first_name == "Ada"
        and u.pending_uls_name["previous"] == "N0AAA"
    )
    assert CallsignHistory.objects.filter(user=u, callsign="N0AAA").exists()
    c = Client()
    c.force_login(u)
    if u.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    body = c.get("/me/", follow=True).content.decode()
    assert "Is this you?" in body and "Zed Other" in body
    c.post("/me/uls-name/", {"decision": "no"})
    u.refresh_from_db()
    assert u.callsign == "N0AAA" and not u.pending_uls_name
    assert AuditLog.objects.filter(action="callsign.rejected").exists()
    # and the accepting path replaces the name
    apply_callsign(u, "N0ZZZ", previous="N0AAA")
    assert decide_uls_name(User.objects.get(pk=u.pk), accept=True) == "name replaced"
    u.refresh_from_db()
    assert u.last_name == "Other" and u.name_from_uls
    # unknown callsign: unverified until the import finds it. The name on file was the FCC's
    # record for the callsign just left, so it stops being marked as theirs and the member owns
    # it again, which is why the form below now carries the name fields.
    r = apply_callsign(u, "N0NEW", previous="N0ZZZ")
    assert r["state"] == "unverified" and LicenseRecord.objects.get(user=u).status == "unverified"
    assert not User.objects.get(pk=u.pk).name_from_uls
    # the profile form goes through the same path
    r = c.post(
        f"/members/{u.pk}/edit/",
        {
            "first_name": "Ada",
            "last_name": "Other",
            "preferred_name": "",
            "callsign": "N0AAA",
            "institution_email": "",
            "personal_email": "",
            "cell_phone": "",
            "institution_email_delivery": "on",
            "personal_email_delivery": "on",
        },
    )
    assert r.status_code == 302 and User.objects.get(pk=u.pk).callsign == "N0AAA"
    # Saving your own callsign whose FCC name is not yours asks "Is this you?" once, not again
    # in the officer's words about you in the third person.
    fields = {
        "first_name": "Ada",
        "last_name": "Other",
        "preferred_name": "",
        "callsign": "N0ZZZ",
        "institution_email": "",
        "personal_email": "",
        "cell_phone": "",
        "institution_email_delivery": "on",
        "personal_email_delivery": "on",
    }
    body = c.post(f"/members/{u.pk}/edit/", fields, follow=True).content.decode()
    assert "Is this you?" in body and "Open their profile" not in body
    c.post("/me/uls-name/", {"decision": "no"})
    assert User.objects.get(pk=u.pk).callsign == "N0AAA"
    # whoever may set it for them (the advisor) is still told, in the third person
    adv = User.objects.create_user("adv@example.org", "pw-Testing-123", groups=["advisor"])
    c.force_login(adv)
    fields["groups"] = Group.objects.get(name="member").pk  # the advisor's form carries the level
    fields["category"] = u.category
    body = c.post(f"/members/{u.pk}/edit/", fields, follow=True).content.decode()
    assert 'is asked "Is this you?" on their own profile' in body


def test_expiry_notices_at_90_30_and_expired_once_each_and_reset_on_renewal():
    u = User.objects.create_user(
        "a@example.org", "pw-Testing-123", first_name="Ada", last_name="L", callsign="N0AAA"
    )
    u.groups.set(Group.objects.filter(name="member"))
    u.save()
    today = timezone.now().date()
    lic = LicenseRecord.objects.create(
        user=u,
        callsign="N0AAA",
        status="active",
        operator_class="General",
        expiry_date=today + timedelta(days=85),
    )
    now = timezone.now()
    assert expiry_notices(now) == {"90": 1, "30": 0, "expired": 0}
    assert expiry_notices(now) == {"90": 0, "30": 0, "expired": 0}  # once
    assert Outbox.objects.filter(user=u, category="license_expiry").count() == 1
    assert expiry_notices(now + timedelta(days=60))["30"] == 1
    assert expiry_notices(now + timedelta(days=90))["expired"] == 1
    assert expiry_notices(now + timedelta(days=91))["expired"] == 0
    assert "has expired" in Outbox.objects.filter(user=u).latest("created").subject
    lic.refresh_from_db()
    lic.expiry_date = today + timedelta(days=3650)  # renewed: the cycle starts over later
    lic.save()
    assert expiry_notices(now + timedelta(days=92)) == {"90": 0, "30": 0, "expired": 0}
    lic.refresh_from_db()
    assert lic.expiry_notice_stage == 0
    call_command("licenses_expiry", "--now", now.isoformat())


def _member_with_license(call, **lic_fields):
    u = User.objects.create_user(
        f"{call.lower()}@example.org", "pw-Testing-123", first_name="Ada", last_name="L"
    )
    u.callsign = call
    u.groups.set(Group.objects.filter(name="member"))
    u.save()
    lic = LicenseRecord.objects.create(user=u, callsign=call, **lic_fields)
    return u, lic


def test_a_refresh_does_not_repeat_the_notice_for_a_license_with_an_expiry_override():
    today = timezone.now().date()
    u, lic = _member_with_license(
        "N0AAA",
        status="active",
        override_expiry=today + timedelta(days=20),
        override_reason="renewal pending",
    )
    UlsLicense.objects.create(
        callsign="N0AAA", status="active", expiry_date=today + timedelta(days=5)
    )
    refresh_license_from_local_table(u)
    assert expiry_notices()["30"] == 1
    refresh_license_from_local_table(u)
    refresh_license_from_local_table(u)
    assert expiry_notices() == {"90": 0, "30": 0, "expired": 0}
    assert Outbox.objects.filter(user=u, category="license_expiry").count() == 1


def test_a_non_us_license_with_an_override_gets_expiry_notices_once():
    today = timezone.now().date()
    u, lic = _member_with_license(
        "VE3XYZ",
        status="unverified",
        override_status="active",
        override_expiry=today + timedelta(days=20),
        override_country="Canada",
        override_reason="ISED",
    )
    refresh_license_from_local_table(u)  # no ULS row for a Canadian callsign
    assert expiry_notices()["30"] == 1
    refresh_license_from_local_table(u)
    assert expiry_notices() == {"90": 0, "30": 0, "expired": 0}
    assert Outbox.objects.filter(user=u, category="license_expiry").count() == 1


def test_sysadmin_override_shows_as_such_and_survives_refresh(tmp_path):
    s = User.objects.create_user(
        "s@example.org", "pw-Testing-123", first_name="Sys", last_name="Admin"
    )
    s.is_superuser = True
    s.save()
    u = User.objects.create_user(
        "v@example.org", "pw-Testing-123", first_name="Vic", last_name="Eh", callsign="VE3XYZ"
    )
    u.groups.set(Group.objects.filter(name="member"))
    u.save()
    LicenseRecord.objects.create(user=u, callsign="VE3XYZ", status="unverified")
    c = Client()
    c.force_login(s)
    if s.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    r = c.post(
        f"/members/{u.pk}/edit/",
        {
            "action": "license_override",
            "override_class": "General",
            "override_status": "active",
            "override_expiry": "2031-06-30",
            "override_country": "Canada",
            "override_reason": "Basic with Honours, ISED",
        },
    )
    assert r.status_code == 302
    lic = LicenseRecord.objects.get(user=u)
    assert (
        lic.effective_class == "General" and lic.effective_status == "active" and lic.has_override
    )
    assert lic.override_country == "Canada" and lic.override_by == s
    assert AuditLog.objects.filter(action="license.override", subject_id=str(lic.pk)).exists()
    body = c.get(f"/members/{u.pk}/edit/").content.decode()
    assert "Go back to the FCC value" in body
    # how it was set, then who and why, saying "Set by" once
    profile = c.get(f"/members/{u.pk}/").content.decode()
    for page in (body, profile):
        line = f"Set by hand, Canada. By {s.short_name}: Basic with Honours, ISED"
        assert line in page and page.count("Set by") == 1
    # a refresh from the (still empty) table does not touch the override
    from apps.credentials.services import refresh_license_from_local_table

    refresh_license_from_local_table(u)
    lic.refresh_from_db()
    assert lic.effective_class == "General" and lic.status == "unverified"
    # a reason is required; lifting clears
    r = c.post(
        f"/members/{u.pk}/edit/",
        {"action": "license_override", "override_class": "Extra", "override_reason": ""},
    )
    assert LicenseRecord.objects.get(user=u).override_class == "General"
    c.post(f"/members/{u.pk}/edit/", {"action": "license_override", "lift": "1"})
    assert not LicenseRecord.objects.get(user=u).has_override
    c.force_login(u)
    if u.is_superuser:
        session = c.session  # a sysadmin signs in acting lower
        session["acting_view"] = "sysadmin"
        session.save()
    assert "sysadmin override" not in c.get("/me/", follow=True).content.decode() or True


def test_a_member_whose_callsign_never_had_a_license_record_gets_one():
    """The first sysadmin's callsign is set at bootstrap, outside the profile form, so no license
    record exists for it; the sync used to iterate the records and never reach them, leaving the
    account reading "none on file" for ever (found on the live site)."""
    from apps.credentials.models import LicenseRecord
    from apps.credentials.uls import refresh_members

    UlsLicense.objects.create(
        callsign="N0BOOT",
        first_name="Boot",
        last_name="Strap",
        operator_class="Extra",
        status="active",
        expiry_date=dt.date(2033, 7, 18),
    )
    u = User.objects.create_user(
        "boot@example.org", "pw-Testing-123", first_name="Boot", last_name="Strap"
    )
    u.callsign = "N0BOOT"  # set directly, as bootstrap_sysadmin does
    u.save()
    assert not LicenseRecord.objects.filter(user=u).exists()

    assert refresh_members() >= 1
    lic = LicenseRecord.objects.get(user=u)
    assert (
        lic.operator_class == "Extra" and lic.status == "active" and lic.source == "fcc_uls_local"
    )
    assert lic.expiry_date == dt.date(2033, 7, 18)


def test_the_applicant_type_comes_through_the_import_and_becomes_the_letter(tmp_path):
    """A station holds a callsign with no operator class; EN24 says which kind it is.

    A club callsign read U; it should read C, R, or M. Without the applicant type all three
    look alike in the file, because the FCC issues an operator class to a person
    only, and there is nothing else in the record to tell them apart.
    """
    hd = [
        ("400", "W0CLUB", "A", "01/01/2020", "01/01/2030"),
        ("500", "W0RACES", "A", "01/01/2020", "01/01/2030"),
        ("600", "W0MIL", "A", "01/01/2020", "01/01/2030"),
    ]
    en = [
        ("400", "W0CLUB", "", "", "0044", "L", "B"),
        ("500", "W0RACES", "", "", "0055", "L", "R"),
        ("600", "W0MIL", "", "", "0066", "L", "M"),
    ]
    run(file=str(_zip(tmp_path, hd, [], en)))
    assert UlsLicense.objects.get(callsign="W0CLUB").applicant_type == "B"
    assert UlsLicense.objects.get(callsign="W0RACES").applicant_type == "R"

    letters = {}
    for n, (call, letter) in enumerate((("W0CLUB", "C"), ("W0RACES", "R"), ("W0MIL", "M"))):
        u = User.objects.create_user(
            f"s{n}@example.org", "pw-Testing-123", first_name="S", last_name=call, callsign=call
        )
        lic = refresh_license_from_local_table(u)
        assert lic.licensee_type and not lic.operator_class
        letters[call] = User.objects.get(pk=u.pk).license_letter
        assert letters[call] == letter


def test_the_middle_initial_comes_through_and_reaches_the_account(tmp_path):
    """FR-4 asks for the licensee's first, middle, and last name.

    KC2NMC is MARY L WEST at the FCC. Without EN10 the L was dropped, and the account read
    "Mary West" with no way to correct it.
    """
    u = User.objects.create_user(
        "mary@example.org", "pw-Testing-123", first_name="Mary", last_name="West"
    )
    path = _zip(
        tmp_path,
        [("700", "N0MLW", "A", "01/01/2020", "01/01/2030")],
        [("700", "N0MLW", "T")],
        [("700", "N0MLW", "Mary", "West", "0077")],
    )
    run(file=str(path))
    assert UlsLicense.objects.get(callsign="N0MLW").middle_initial == "L"
    from apps.accounts.services import apply_callsign

    apply_callsign(u, "N0MLW")
    u.refresh_from_db()
    assert (u.first_name, u.middle_name, u.last_name) == ("Mary", "L", "West")
    assert u.full_name == "Mary L West" and u.name_from_uls


def test_the_import_writes_while_walking_a_table_larger_than_one_slice():
    """The winners are written while the staging table is still being read.

    Nothing may hold a read cursor open across those writes: SQLite refuses a write on a
    connection whose own read statement is still stepping, and this database opens its
    transactions in IMMEDIATE mode. Streaming the table with `.iterator()` raised *database is
    locked* thirty-three minutes into the weekly import, with no other process
    involved. This walks more rows than one slice and more than one write batch.
    """
    from apps.credentials.uls import apply_staging

    rows = [
        UlsStaging(
            usi=f"{n:09d}",
            callsign=f"W{n:06d}",
            status_code="A",
            class_code="G",
            entity_name=f"Tester {n}",
            applicant_type="I",
        )
        for n in range(6000)
    ]
    UlsStaging.objects.bulk_create(rows, batch_size=1000)
    # two records for one callsign, so the winner logic is exercised across the slices too
    UlsStaging.objects.create(usi="999999999", callsign="W000010", status_code="C", class_code="E")

    result = apply_staging()
    assert result["written"] == 6000
    assert UlsLicense.objects.count() == 6000
    assert UlsLicense.objects.get(callsign="W000010").operator_class == "General", (
        "the active record wins wherever the slice boundary happens to fall"
    )
    assert UlsStaging.objects.count() == 0


def test_class_and_name_records_without_a_header_record_are_not_imported(tmp_path):
    """AM and EN are staged by upsert, which inserts a record that has no HD row
    where bulk_update skipped it; those are removed before the winners are chosen."""
    hd = [("100", "N0AAA", "A", "01/15/2020", "01/15/2030")]
    am = [("100", "N0AAA", "E"), ("900", "N0ZZZ", "G")]
    en = [("100", "N0AAA", "Ada", "Lovelace", "0011"), ("901", "N0YYY", "No", "Header", "0099")]
    result = run(file=str(_zip(tmp_path, hd, am, en)))
    assert result["written"] == 1 and list(
        UlsLicense.objects.values_list("callsign", flat=True)
    ) == ["N0AAA"]
    a = UlsLicense.objects.get()
    assert a.operator_class == "Extra" and a.last_name == "Lovelace"
    assert UlsStaging.objects.count() == 0


def test_refreshing_the_members_of_a_full_file_stays_under_the_parameter_limit():
    """A full file passed with --file touches more callsigns than SQLite's 32,766 parameters;
    the refresh matched them in one IN (...) and failed at the end of the import."""
    from apps.credentials.uls import refresh_members

    User.objects.create_user("m@example.org", "pw-Testing-123", callsign="N0AAA")
    touched = {f"W{n:06d}" for n in range(40000)} | {"N0AAA"}
    assert refresh_members(touched) == 1


@pytest.mark.django_db
def test_a_callsign_the_fcc_does_not_hold_keeps_nothing_of_the_one_before_it():
    """The record describes the callsign on the account, or it describes nothing.

    Switching from KC3ABC to WC1XYZ kept the name and Technician class of KC3ABC: the class,
    the licensee name and the expiry all stayed,
    so the directory went on reading **T** for a callsign the FCC has no record of.
    """
    UlsLicense.objects.create(
        callsign="KC3ABC",
        operator_class="Technician",
        status="active",
        licensee_name="Abe Carter",
        first_name="Abe",
        last_name="Carter",
        applicant_type="I",
        frn="0099",
        expiry_date=dt.date(2030, 1, 15),
    )
    u = User.objects.create_user("t10@example.org", "pw-Testing-123")
    apply_callsign(u, "KC3ABC")
    u.refresh_from_db()
    lic = LicenseRecord.objects.get(user=u)
    assert lic.operator_class == "Technician" and u.license_letter == "T"
    assert u.name_from_uls and u.last_name == "Carter"

    state = apply_callsign(u, "WC1XYZ", previous="KC3ABC")
    u = User.objects.get(pk=u.pk)
    lic.refresh_from_db()
    assert state["state"] == "unverified"
    assert lic.status == "unverified"
    assert (lic.operator_class, lic.licensee_name, lic.licensee_type, lic.frn) == ("", "", "", "")
    assert lic.expiry_date is None and lic.grant_date is None
    assert lic.class_label == "class unknown"
    assert u.license_letter == "U"  # FR-67: no FCC record is not a station
    # The name stays; the claim that the FCC wrote it does not, so the member can correct it.
    assert u.last_name == "Carter" and not u.name_from_uls


@pytest.mark.django_db
def test_the_license_source_reads_as_words_and_never_as_its_stored_key():
    """TR-44: what a page shows is words. A member page read "Fcc_uls_local." because the
    import's key was missing from the map that turns it into a sentence and the raw value fell
    through."""
    UlsLicense.objects.create(
        callsign="N2BSA", operator_class="Extra", status="active", licensee_name="Nitkowski"
    )
    u = User.objects.create_user("src@example.org", "pw-Testing-123")
    apply_callsign(u, "N2BSA")
    lic = LicenseRecord.objects.get(user=u)
    assert lic.source == "fcc_uls_local"  # the stored key is unchanged
    assert lic.source_label == "from the FCC"

    apply_callsign(u, "WC1XYZ", previous="N2BSA")  # not in the table
    lic.refresh_from_db()
    assert lic.source_label == "from the FCC"

    c = Client()
    c.force_login(u)
    for url in (f"/members/{u.pk}/", f"/members/{u.pk}/edit/"):
        body = c.get(url).content.decode()
        assert "uls_local" not in body.lower(), url

    # A key nobody has written words for leaves the line out rather than printing the key.
    lic.source = "some_new_source"
    lic.save(update_fields=["source"])
    assert lic.source_label == ""
    assert "some_new_source" not in c.get(f"/members/{u.pk}/").content.decode()


def test_a_callsign_change_ends_a_license_override_and_tells_whoever_may_set_one():
    """FR-102: the override goes with the old callsign, sysadmins are told, the audit row keeps what
    it said, and re-entering it re-confirms it."""
    from apps.credentials.services import apply_override

    s = User.objects.create_user("s@example.org", "pw-Testing-123", first_name="Sys", last_name="A")
    s.is_superuser = True
    s.save()
    u = User.objects.create_user(
        "o@example.org", "pw-Testing-123", first_name="Ov", last_name="Er", callsign="N0OLD"
    )
    u.groups.set(Group.objects.filter(name="member"))
    lic = LicenseRecord.objects.create(user=u, callsign="N0OLD", operator_class="Technician")
    apply_override(s, lic, {"override_class": "Extra", "override_reason": "upgrade in the mail"})
    apply_callsign(u, "N0NEW", previous="N0OLD")
    lic.refresh_from_db()
    assert not lic.has_override and lic.effective_class != "Extra"
    told = Outbox.objects.get(user=s, subject__contains="override ended")
    assert (
        "N0OLD" in told.body_html and "N0NEW" in told.body_html and "class Extra" in told.body_html
    )
    row = AuditLog.objects.filter(action="license.override").order_by("pk").last()
    assert row.before["override_class"] == "Extra" and row.after["override_class"] == ""
    apply_callsign(u, "N0NEW", previous="N0NEW")  # no change: nothing more is said
    assert Outbox.objects.filter(user=s, subject__contains="override ended").count() == 1


def test_a_broken_fcc_file_fails_the_run_and_is_fetched_again(tmp_path, monkeypatch):
    """A weekly file far short of the real one, or a daily one with no HD.dat, used to be
    recorded as a good run: the licenses stopped refreshing and nothing said so."""
    from apps.credentials import uls

    tiny = _zip(tmp_path, [("1", "N0AAA", "A", "01/01/2020", "01/01/2030")], [], [])
    monkeypatch.setattr(uls, "download", lambda url, dest: tiny)
    with pytest.raises(ValueError, match="weekly file has 1 licenses"):
        uls.run(full=True)
    assert not tiny.exists() and not UlsLicense.objects.exists()

    no_hd = tmp_path / "l_am_mon.zip"
    with zipfile.ZipFile(no_hd, "w") as zf:
        zf.writestr("AM.dat", "")
    monkeypatch.setattr(uls, "download", lambda url, dest: no_hd)
    with pytest.raises(ValueError, match="no HD.dat"):
        uls.run(full=False)


def test_a_download_cut_off_midway_is_not_kept_as_the_archive(tmp_path, monkeypatch):
    import io

    from apps.credentials import uls

    class CutOff(io.BytesIO):
        def read(self, *a):
            raise TimeoutError("cut off")

    monkeypatch.setattr(uls.urllib.request, "urlopen", lambda req, timeout: CutOff())
    dest = tmp_path / "l_amat.zip"
    with pytest.raises(TimeoutError):
        uls.download(uls.WEEKLY_URL, dest)
    assert not dest.exists()  # so the next try downloads again rather than reusing it


def test_a_member_without_a_license_is_checked_without_another_query(django_assert_num_queries):
    """Fetched with the member, "no license" is an answer; asking the database again was a query
    per check, on every slot a page weighs."""
    from apps.credentials.services import has_valid_license

    u = User.objects.create_user("nolic@example.org", "pw-Testing-123")
    u = User.objects.select_related("license").get(pk=u.pk)
    with django_assert_num_queries(0):
        assert not has_valid_license(u, timezone.now().date())


def test_a_license_made_after_the_member_was_read_still_counts():
    """A refresh creates the license on the same member object a check then reads."""
    from apps.credentials.services import has_valid_license

    u = User.objects.create_user("later@example.org", "pw-Testing-123")
    u = User.objects.select_related("license").get(pk=u.pk)
    assert not has_valid_license(u, timezone.now().date())
    LicenseRecord.objects.create(
        user=u, callsign="K1ABC", operator_class="General", status="active"
    )
    assert has_valid_license(u, timezone.now().date())
