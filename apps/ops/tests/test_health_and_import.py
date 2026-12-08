from io import StringIO
from pathlib import Path

import pytest
from django.core.management import call_command
from django.test import Client

from apps.credentials.models import AgreementTemplate
from apps.ops.models import ClubSetting

pytestmark = pytest.mark.django_db


def test_healthz_ok():
    r = Client().get("/healthz")
    assert r.status_code == 200 and r.json()["db"] == "ok"


def test_the_too_many_requests_page_is_the_sites_own_and_says_429():
    """TR-18: what a rate limit in front of the application shows instead of a bare error."""
    call_command("club_import")
    r = Client().get("/too-many-requests/")
    assert r.status_code == 429 and "<h1>Too many requests</h1>" in r.content.decode()


def test_the_import_creates_a_club_once_and_never_again():
    """Technical addendum A36: after the club is created, the database is the only place its settings live. A
    second import, as a deploy that still calls it would run, changes nothing."""
    out = StringIO()
    call_command("club_import", stdout=out)
    assert ClubSetting.objects.get(key="club.name").value == "Example Amateur Radio Club"
    first = AgreementTemplate.objects.get(key="station_access.example", is_current=True)
    assert first.is_example and "agreements: 2 published" in out.getvalue()
    s = ClubSetting.objects.get(key="club.short_name")
    s.value, s.source = "Edited", "interface"
    s.save()
    out = StringIO()
    call_command("club_import", stdout=out)
    assert "already set up" in out.getvalue()
    assert ClubSetting.objects.get(key="club.short_name").value == "Edited"
    assert AgreementTemplate.objects.filter(key="station_access.example").count() == 1


def test_a_failed_import_leaves_no_club_behind(tmp_path):
    """An import that stops part way writes nothing, so the next run can make the club; a
    half-made one would read as "already set up" for good."""
    import yaml
    from django.core.management.base import CommandError

    agreement = {"key": "a", "credential": "no_such", "file": "a.html", "title": "A"}
    (tmp_path / "club.yaml").write_text(yaml.safe_dump({"agreements": [agreement]}))
    (tmp_path / "a.html").write_text("<p>Text</p>")
    with pytest.raises(CommandError, match="unknown credential no_such"):
        call_command("club_import", str(tmp_path), stdout=StringIO())
    assert not ClubSetting.objects.filter(key="club.name").exists()


def test_a_clubs_own_images_come_with_its_directory(tmp_path, settings):
    """A club created from its own directory gets its logo as if uploaded on Settings: the
    file under MEDIA_ROOT/branding/, the setting pointing there."""
    import yaml

    from apps.ops.config import branding_url, setting

    settings.MEDIA_ROOT = tmp_path / "media"
    (tmp_path / "img").mkdir()
    (tmp_path / "img" / "seal.PNG").write_bytes(b"png bytes")
    data = {"branding": {"logo": "img/seal.PNG", "favicon": "img/missing.png"}}
    (tmp_path / "club.yaml").write_text(yaml.safe_dump(data))
    call_command("club_import", str(tmp_path), stdout=StringIO())
    assert setting("branding.logo") == "media/branding/logo.png"
    assert (settings.MEDIA_ROOT / "branding" / "logo.png").read_bytes() == b"png bytes"
    assert branding_url(setting("branding.logo")).startswith("/branding/logo.png?v=")
    assert setting("branding.favicon") == "img/missing.png"  # absent file: left as written


def test_a_release_reaches_an_existing_club_after_migrate():
    """What a release adds arrives with `migrate`, not with an import: a capability's row, a
    message template, and a setting's shipped default for a key the club has no row for."""
    from django.contrib.auth.models import Permission

    from apps.comms.models import MessageTemplate
    from apps.ops.apps import bring_the_application_up_to_date
    from apps.ops.config import setting

    call_command("club_import", stdout=StringIO())
    Permission.objects.filter(codename="view_audit_log").delete()
    MessageTemplate.objects.filter(key="invitation").delete()
    ClubSetting.objects.filter(key="defaults.waitlist_offer_hours").delete()
    bring_the_application_up_to_date(sender=None)
    assert Permission.objects.filter(codename="view_audit_log").exists()
    assert MessageTemplate.objects.filter(key="invitation").exists()
    assert setting("defaults.waitlist_offer_hours") == 12


def test_signin_page_renders_for_anonymous():
    r = Client().get("/accounts/login/")
    assert r.status_code == 200 and b"Sign in" in r.content or b"Sign In" in r.content


def test_dashboard_requires_login():
    r = Client().get("/")
    assert r.status_code == 302 and "/accounts/login/" in r["Location"]


def test_manifest_carries_the_installations_name_not_the_products():
    ClubSetting.objects.update_or_create(key="club.short_name", defaults={"value": "Test ARC"})
    ClubSetting.objects.update_or_create(
        key="club.name", defaults={"value": "Test Amateur Radio Club"}
    )
    r = Client().get("/manifest.webmanifest", HTTP_HOST="testserver")
    body = r.json()
    assert r["Content-Type"].startswith("application/manifest+json")
    assert body["name"] == "Test ARC Operations (testserver)" and body["short_name"] == "Test ARC"
    assert "ARCOps" not in body["name"] and body["start_url"] == "/"


def test_service_worker_is_served_at_the_root_uncached(client):
    r = client.get("/sw.js")
    assert r.status_code == 200 and b"ops-shell-v" in r.content
    assert "no-cache" in r["Cache-Control"] and r["Service-Worker-Allowed"] == "/"


@pytest.mark.django_db
def test_the_manifest_declares_each_icon_at_its_real_size():
    """A browser decides whether a site can be installed, and which icon to put on the home
    screen, from the sizes a manifest declares. "any" means scalable, which a PNG is not, so the
    club's 512px logo was being passed over for the smaller one."""
    import json

    from django.core.management import call_command
    from django.test import Client

    call_command("club_import")
    body = json.loads(Client().get("/manifest.webmanifest", HTTP_HOST="testserver").content)
    icons = {i["src"]: i for i in body["icons"]}
    assert icons, "a manifest with no icon cannot be installed"
    for icon in icons.values():
        assert icon["type"] in ("image/png", "image/svg+xml")
        if icon["type"] == "image/png":
            width, _, height = icon["sizes"].partition("x")
            assert width.isdigit() and height.isdigit(), icon
    big_enough = [
        i
        for i in icons.values()
        if i["type"] == "image/svg+xml" or int(i["sizes"].split("x")[0]) >= 192
    ]
    assert big_enough, "one icon at least as large as a launcher wants, or a scalable one"


@pytest.mark.django_db
def test_an_installed_icon_is_offered_for_the_phones_own_mask():
    """The app icon on a home screen carries less white space: a launcher shrinks an icon of unknown
    shape onto a white tile. One declared maskable is drawn to the edge and cropped to the
    launcher's shape instead."""
    import json

    from django.core.management import call_command
    from django.test import Client

    call_command("club_import")
    body = json.loads(Client().get("/manifest.webmanifest", HTTP_HOST="testserver").content)
    purposes = {i.get("purpose") for i in body["icons"]}
    assert "maskable" in purposes, "without one the phone pads the icon itself"
    assert "any" in purposes, "and one that is not cropped, for everywhere else"


@pytest.mark.django_db
def test_a_club_directory_is_laid_over_the_shipped_defaults(tmp_path):
    """A directory a club is created from is laid over the shipped defaults, not a replacement
    for them: one written for an older release still gives the import every key."""
    from apps.ops.config import load_yaml

    (tmp_path / "club.yaml").write_text(
        "club:\n  name: Overlay Radio Club\nmember_categories:\n  - { key: only, label: Only }\n",
        encoding="utf-8",
    )
    data = load_yaml(tmp_path)

    assert data["club"]["name"] == "Overlay Radio Club", "the overlay's own answer wins"
    assert "short_name" in data["club"], "and the shipped answer fills the gap beside it"
    assert data["member_categories"] == [{"key": "only", "label": "Only"}], (
        "a list the club states is taken whole, not added to ours"
    )
    assert "security" in data, "a namespace the overlay has never heard of still arrives"


def _levels(tmp_path, officer):
    """A configuration directory whose officer holds `officer`; the rest as shipped."""
    import yaml

    from apps.ops.config import load_yaml

    shipped = load_yaml(Path(__file__).resolve().parents[3] / "config")["access_groups"]
    rows = [dict(r, capabilities=officer) if r["key"] == "officer" else r for r in shipped]
    (tmp_path / "club.yaml").write_text(yaml.safe_dump({"access_groups": rows}))
    return tmp_path


def _held(name):
    from django.contrib.auth.models import Group

    return {p.codename for p in Group.objects.get(name=name).permissions.all()}


def test_the_files_levels_reach_an_install_whose_levels_the_migrations_made(tmp_path):
    out = StringIO()
    call_command(
        "club_import", str(_levels(tmp_path, ["view_directory", "view_reports"])), stdout=out
    )
    assert _held("officer") == {"view_directory", "view_reports"}
    line = next(x for x in out.getvalue().splitlines() if "officer:" in x)
    assert line.startswith("  officer: now as the file (removed ") and "create_events" in line
    assert _held("member") == {"view_directory"}  # unchanged, and not named
    assert "member:" not in out.getvalue()


def test_a_level_edited_in_the_interface_is_kept_and_said_to_differ(tmp_path):
    from apps.ops.audit import record

    record(None, "group.capabilities_changed", None, after={"group": "officer", "capabilities": []})
    before = _held("officer")
    out = StringIO()
    call_command("club_import", str(_levels(tmp_path, ["view_directory"])), stdout=out)
    assert _held("officer") == before
    assert "officer: kept, edited in the interface; the file differs" in out.getvalue()


def test_the_shipped_file_and_the_migrations_make_the_same_levels():
    """A migration that changes a level must change club.example.yaml with it: the import makes
    the levels what the file says, so a file left behind would undo the migration at deploy."""
    from django.contrib.auth.models import Group

    from apps.ops.config import load_yaml

    shipped = load_yaml(Path(__file__).resolve().parents[3] / "config")["access_groups"]
    assert {r["key"]: set(r["capabilities"]) for r in shipped} == {
        g.name: _held(g.name) for g in Group.objects.all()
    }
