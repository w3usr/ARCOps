"""A refused field says why to a screen reader: the box points at its error by
aria-describedby, and the error is there under that id."""

import re

import pytest
from django.test import Client

from apps.accounts.models import User

pytestmark = pytest.mark.django_db


def _described(body: str, name: str) -> tuple[str, str]:
    """The box named `name`: its whole tag, and the text of what it says describes it."""
    tag = re.search(rf'<(?:input|select|textarea)[^>]*name="{re.escape(name)}"[^>]*>', body)
    assert tag, f"no box named {name}"
    ref = re.search(r'aria-describedby="([^"]+)"', tag.group(0))
    assert ref, f"{name} points at nothing: {tag.group(0)}"
    target = re.search(rf'<(\w+)[^>]*\bid="{re.escape(ref.group(1))}"[^>]*>(.*?)</\1>', body, re.S)
    assert target, f"{name} points at {ref.group(1)}, which is not on the page"
    return tag.group(0), re.sub(r"<[^>]+>", "", target.group(2))


def test_a_refused_sign_in_field_points_at_its_error():
    r = Client().post("/accounts/login/", {"login": "", "password": "anything"})
    tag, said = _described(r.content.decode(), "login")
    assert 'aria-invalid="true"' in tag
    assert "required" in said


def test_a_refused_setting_points_at_its_error():
    u = User.objects.create_user(
        "sysadmin@example.org", "pw-Testing-123", is_superuser=True, first_name="A", last_name="B"
    )
    c = Client()
    c.force_login(u)
    session = c.session  # a sysadmin signs in acting lower; this is the raised view
    session["acting_view"] = "sysadmin"
    session.save()
    r = c.post("/ops/settings/", {"club.timezone": "Nowhere/Atall"})
    tag, said = _described(r.content.decode(), "club.timezone")
    assert 'aria-invalid="true"' in tag
    assert "not a known time zone" in said
