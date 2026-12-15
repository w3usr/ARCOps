"""Forms handed to the sign-in library (ACCOUNT_FORMS)."""

from __future__ import annotations

import time

from allauth.account import forms as allauth_forms
from allauth.account.forms import default_token_generator  # the library's email-aware one
from allauth.account.internal import flows
from django import forms
from django.conf import settings
from django.contrib.auth.password_validation import (
    password_validators_help_text_html,
    validate_password,
)

from .addresses import sign_in_addresses
from .models import User


class ResetPasswordForm(allauth_forms.ResetPasswordForm):
    """A reset may be asked for with any address that signs the member in. The mail goes to the
    address typed. An unknown address gets no mail at all (the library's default sends an
    "unknown account" mail pointing at a signup page this site does not have); the page says the
    same thing either way."""

    def clean_email(self) -> str:
        self.started = time.monotonic()
        email = self.cleaned_data["email"].lower().strip()
        # The same addresses that sign a member in, so the two doors match: an address merely
        # typed into a profile moves nobody's password.
        self.users = [
            u
            for u in User.objects.by_address(email).filter(is_active=True)
            if email in sign_in_addresses(u)
        ]
        return email

    def save(self, request, **kwargs) -> str:
        email = self.cleaned_data["email"]
        if self.users:
            # The key view checks the link with the library's email-aware generator; the mail
            # must be made with the same one, or every link reads "Bad Token" (found live,
            # after this form first shipped with Django's generator here).
            token_generator = kwargs.get("token_generator", default_token_generator)
            flows.password_reset.request_password_reset(request, email, self.users, token_generator)
        # Mailing a known address takes longer than skipping an unknown one, so both answers wait
        # out the same floor (FR-107). shortcut: a send slower than the floor still shows; queue
        # the mail off the request if that is ever measured.
        floor = getattr(settings, "PASSWORD_RESET_FLOOR_SECONDS", 0.5)
        time.sleep(
            max(0.0, floor - (time.monotonic() - getattr(self, "started", time.monotonic())))
        )
        return email


# What each of a person's own fields is, for the browser to fill in (WCAG 1.3.5). Every form
# that posts carries autocomplete="off", and a field's own value outranks its form's.
OWN_DETAILS = {
    "first_name": "given-name",
    "middle_name": "additional-name",
    "last_name": "family-name",
    "preferred_name": "nickname",
    "cell_phone": "tel",
    "email": "email",
    "password1": "new-password",
    "password2": "new-password",
}


def name_own_details(form, purposes: dict = OWN_DETAILS) -> None:
    """Say what each of the typist's own fields in `form` is. Never for someone else's details."""
    for name, purpose in purposes.items():
        if name in form.fields:
            form.fields[name].widget.attrs["autocomplete"] = purpose


class OwnDetails:
    """A form where someone types their own details; `own_details` says which fields are theirs."""

    own_details = OWN_DETAILS

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        name_own_details(self, self.own_details)


def password_field(label: str, *, first: bool = False) -> forms.CharField:
    """A password box that keeps what was typed and says the rules before refusing anything.

    `strip=False` is the point. Django's CharField strips by default, which is right for a name
    and wrong for a secret: a password typed with a trailing space was silently shortened before
    it was validated, so twelve characters were refused as eleven with Django's own "must contain
    at least 12 characters", and the value that reached set_password was not the one typed.
    Django's own SetPasswordForm and allauth's PasswordField both set it.
    """
    return forms.CharField(
        widget=forms.PasswordInput,
        label=label,
        strip=False,
        help_text=password_validators_help_text_html() if first else "",
    )


def check_passwords(form, message: str, prefix: str = "", field: str | None = None) -> None:
    """The two password boxes agree and the validators accept the password. A mismatch is put on
    `field` (the form as a whole when None) in the form's own words; a refused password raises."""
    data = form.cleaned_data
    if data.get(f"{prefix}password1") != data.get(f"{prefix}password2"):
        form.add_error(field, message)
    elif data.get(f"{prefix}password1"):
        validate_password(data[f"{prefix}password1"])
