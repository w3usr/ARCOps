"""Profile, invitations, and the invitation-accept (registration) flow."""

from django import forms
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from apps.ops.audit import record
from apps.ops.config import setting
from apps.ops.forms import NoColon

from .addresses import AddressInUse
from .callsign_first import CallsignFirst, names_block
from .consent import PrivacyConsentMixin, consent_field
from .forms import OwnDetails, check_passwords, password_field
from .models import Address, Invitation, User, validate_callsign
from .services import (
    InvitationUsed,
    NeedsMailbox,
    admit_from_invitation,
    create_invitation,
    invitation_text,
    reissue_invitation,
    revoke_invitation,
)


@login_required
def profile(request):
    """Your own account, which is a member page like everyone else's.

    Your profile and your member page are one page, so there is one codebase and one interface
    for both. `/me/` stays as the name the menu, the messages, and
    any bookmark use, and sends you to your own page; a fragment on it survives the redirect.
    """
    return redirect("member_detail", pk=request.user.pk)


@login_required
def profile_edit(request):
    """The editing page for your own account, which is the member edit page."""
    return redirect("member_edit", pk=request.user.pk)


@login_required
@require_http_methods(["GET", "POST"])
def two_factor(request):
    """Turn two-step verification on or off, which is a deliberate act rather than a side effect
    of enrolling a key (§2.6). Turning it on needs something that can
    answer the second step; turning it off is refused where the club requires it, and elsewhere
    asks for Confirm Access first, which comes back here by GET to finish."""

    from . import mfa, reauth

    user = request.user
    back = reverse("two_factor")
    if request.method == "GET" and not reauth.is_confirmed(request, reauth.TWO_FACTOR_OFF, back):
        return redirect("profile")
    wanted = request.method == "POST" and request.POST.get("state") == "on"
    if wanted:
        if not mfa.has_factor(user):
            messages.error(
                request,
                "Add an authenticator app or a passkey first; two-step verification turns "
                "on once there is something to answer with.",
            )
            return redirect("mfa_index")
        user.two_factor_enabled = True
        # Where the club requires it, this date is the grace period's start (mfa.deadline), so
        # switching on again never restarts it: add a key, switch on, delete it, repeat.
        if not (mfa.is_required(user) and user.two_factor_enabled_at):
            user.two_factor_enabled_at = timezone.now()
        user.save(update_fields=["two_factor_enabled", "two_factor_enabled_at"])
        record(user, "two_factor.enabled", user)
        messages.success(request, "Two-step verification is on. Sign-in will ask for it.")
    elif mfa.is_required(user):
        messages.error(
            request, "Your access level requires two-step verification, so it cannot be turned off."
        )
    elif not reauth.is_confirmed(request, reauth.TWO_FACTOR_OFF, back):
        return redirect(reauth.ask(request, reauth.TWO_FACTOR_OFF, back))
    else:
        reauth.spend(request, reauth.TWO_FACTOR_OFF)
        user.two_factor_enabled = False
        user.two_factor_enabled_at = None  # the grace period must start afresh if it is required
        user.save(update_fields=["two_factor_enabled", "two_factor_enabled_at"])
        record(user, "two_factor.disabled", user)
        messages.success(
            request,
            "Two-step verification is off. Any passkey you hold still signs you in.",
        )
    return redirect("profile")


@login_required
def notifications(request):
    """FR-71: one switch per controlled category; unticked means email off. Absence of a row
    means on, so a row is written only when the member turns something off (or back on)."""
    if request.method != "POST":
        return redirect("profile_edit")
    from apps.comms.categories import CONTROLLED

    from .models import NotificationPreference

    wanted = set(request.POST.getlist("email")) & set(CONTROLLED)
    pushed = set(request.POST.getlist("push")) & set(CONTROLLED)
    for key in CONTROLLED:
        NotificationPreference.objects.update_or_create(
            user=request.user,
            category=key,
            defaults={"email": key in wanted, "push": key in pushed},
        )
    # Audited like the same change made from a message's unsubscribe link, so the record does
    # not depend on which door the member came through.
    record(request.user, "preferences.changed", request.user, after={"email": sorted(wanted)})
    messages.success(request, "Notification settings saved.")
    return redirect(reverse("profile_edit") + "#notifications")


class InviteForm(NoColon, forms.Form):
    returning = None  # set by clean() when the address belongs to a member who left
    email = forms.EmailField(
        required=False,
        label="Invitee's email",
        # A minor once got a made-up address derived from the guardian's so that the old
        # account-is-an-address model had something unique to hold; migration 0009 removed
        # both that fabrication and the need for it, and this text outlived it.
        help_text=(
            "Required for an adult. Optional for a member under 18: with one they sign in "
            "read-only, and with none they do not sign in at all and their guardian acts "
            "for them."
        ),
    )
    category = forms.ChoiceField()
    is_minor = forms.BooleanField(required=False, label="The invitee is under 18")
    guardian_email = forms.EmailField(
        required=False,
        label="Guardian's email",
        help_text="Required for a minor; the guardian receives the invitation and every message.",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        cats = setting("member_categories", []) or []
        self.fields["category"].choices = [(c["key"], c["label"]) for c in cats]

    def clean(self):
        # The guardian field is shown only once "under 18" is ticked (templates/accounts/
        # invitations.html); the rule is enforced here regardless of what the page showed.
        data = super().clean()
        if data.get("is_minor"):
            if not data.get("guardian_email"):
                self.add_error("guardian_email", "A guardian's email is required for a minor.")
            elif (data.get("email") or "").lower() == data["guardian_email"].lower():
                self.add_error(
                    "email",
                    "The minor's address cannot be the guardian's; leave it blank if they have none.",
                )
        else:
            data["guardian_email"] = ""
            if not data.get("email"):
                self.add_error("email", "An adult's invitation needs their email address.")
        # An address that already signs somebody in cannot be invited; one that belongs to a
        # member who left can, and the invitation brings their record back rather than starting
        # an empty one (FR-125).
        from .services import returning_account

        address = (data.get("email") or "").strip()
        if address:
            returning, refusal = returning_account(address)
            if refusal:
                self.add_error("email", refusal)
            elif returning is not None and data.get("is_minor"):
                # A minor's invitation reaches the guardian, not this mailbox: it proves nothing.
                self.add_error(
                    "email",
                    "That address belongs to an existing account. To bring a member under 18 "
                    "back, restore their account from Members and add their guardian there.",
                )
            elif returning is not None:
                self.returning = returning
        return data


@login_required
@require_http_methods(["GET", "POST"])
def invitations(request):
    if not request.user.may("invite_members"):
        raise Http404
    created = None
    if request.method == "POST":
        form = InviteForm(request.POST)
        if form.is_valid():
            created = create_invitation(
                request.user,
                form.cleaned_data["email"],
                form.cleaned_data["category"],
                form.cleaned_data["is_minor"],
                form.cleaned_data["guardian_email"] or "",
                base_url=f"{request.scheme}://{request.get_host()}",
            )
            if created.superseded:
                n = created.superseded
                messages.info(
                    request,
                    f"{n} earlier invitation{'' if n == 1 else 's'} to that address "
                    f"{'was' if n == 1 else 'were'} withdrawn, so only the link below works.",
                )
            if form.returning is not None:
                messages.info(
                    request,
                    f"That address belongs to {form.returning.full_name}, who left the club. "
                    "Accepting this invitation brings their record back, with their callsign, "
                    "agreements and history, rather than starting an empty one.",
                )
            form = InviteForm()
    else:
        form = InviteForm()
    return _invitations_page(request, form, created)


def _invitations_page(request, form, created):
    base = f"{request.scheme}://{request.get_host()}"
    return render(
        request,
        "accounts/invitations.html",
        {
            "form": form,
            "created": created,
            "created_text": invitation_text(created, base) if created else "",
            "created_link": f"{base}/me/invite/{created.token}/" if created else "",
            "recent": Invitation.objects.order_by("-created")[:25],
            "base": base,
        },
    )


class AcceptForm(OwnDetails, CallsignFirst, PrivacyConsentMixin, forms.Form):
    callsign = forms.CharField(
        max_length=12,
        required=False,
        validators=[validate_callsign],
        help_text="If you hold one. Your name and license come from the FCC record.",
    )
    first_name = forms.CharField(max_length=80)
    middle_name = forms.CharField(max_length=80, required=False)
    last_name = forms.CharField(max_length=80)
    preferred_name = forms.CharField(max_length=80, required=False)
    cell_phone = forms.CharField(max_length=30, required=False)
    password1 = password_field("Password", first=True)
    password2 = password_field("Password, again")
    consent = consent_field()

    def clean(self):
        data = super().clean()
        check_passwords(self, "The passwords do not match.")
        return data


class GuardianAcceptForm(OwnDetails, CallsignFirst, PrivacyConsentMixin, forms.Form):
    """§2.4: the guardian completes a minor's application. The guardian's own details are asked
    only when no account holds their address."""

    # Only the guardian's own: the member's name and first password are someone else's.
    own_details = {
        "guardian_first_name": "given-name",
        "guardian_last_name": "family-name",
        "guardian_phone": "tel",
        "guardian_password1": "new-password",
        "guardian_password2": "new-password",
    }

    guardian_first_name = forms.CharField(max_length=80, label="Your first name")
    guardian_last_name = forms.CharField(max_length=80, label="Your last name")
    guardian_phone = forms.CharField(max_length=30, label="Your mobile number")
    relationship = forms.CharField(
        max_length=40, label="Your relationship to the member", help_text="Parent, guardian, …"
    )
    guardian_password1 = password_field("A password for your own account", first=True)
    guardian_password2 = password_field("Your password, again")
    first_name = forms.CharField(max_length=80, label="Member's first name")
    middle_name = forms.CharField(max_length=80, required=False, label="Member's middle name")
    last_name = forms.CharField(max_length=80, label="Member's last name")
    preferred_name = forms.CharField(max_length=80, required=False, label="Member's preferred name")
    callsign = forms.CharField(
        max_length=12,
        required=False,
        label="Member's callsign",
        validators=[validate_callsign],
        help_text="If they hold one. Their name and license come from the FCC record.",
    )
    cell_phone = forms.CharField(
        max_length=30, required=False, label="Member's mobile number (optional)"
    )
    minor_email = forms.EmailField(
        required=False,
        label="Member's own email (optional)",
        help_text="Leave it blank if they have none: they cannot sign in until an address of their own is added, and every message reaches you.",
    )
    password1 = password_field("Member's initial password", first=True)
    password2 = password_field("Member's password, again")
    consent = consent_field()
    consent_after = "and consent on the member's behalf"
    no_callsign_label = "They do not have a callsign"
    is_me_label = "This is them"
    is_me_error = "Tick this if the FCC's record is theirs; if it is not, check the callsign."
    record_help = (
        "Their name comes from this record. Not them? Check the callsign. To have them known by "
        "another name in the club, fill in their preferred name."
    )

    def __init__(self, *args, guardian_exists: bool, guardian_email: str = "", **kwargs):
        super().__init__(*args, **kwargs)
        self.guardian_email = guardian_email.lower()
        if guardian_exists:
            for f in list(self.fields):
                if f.startswith("guardian_"):
                    self.fields.pop(f)

    def clean(self):
        data = super().clean()
        check_passwords(self, "The member's passwords do not match.", field="password2")
        addr = (data.get("minor_email") or "").lower()
        if addr and addr == self.guardian_email:
            self.add_error(
                "minor_email", "That is your own address; leave it blank if the member has none."
            )
        # Any holder, confirmed or not: the guardian never proved this address, so a closed
        # account at it must not be brought back as their ward (FR-125 needs proof).
        elif addr and User.objects.by_address(addr).exists():
            self.add_error("minor_email", "An account already uses that address.")
        if "guardian_password1" in self.fields:
            check_passwords(self, "Your passwords do not match.", "guardian_", "guardian_password2")
        return data


def guardian_category() -> str:
    """A guardian is any adult with an account; guardianship is a relationship, not a membership
    category. A parent who joins only to manage a minor's account is a
    community member where the club has that category, and uncategorised where it does not; an
    officer can set it to whatever is right."""
    keys = {c["key"] for c in (setting("member_categories", []) or [])}
    return "community" if "community" in keys else ""


def signed_in_elsewhere(request, what: str, address: str = ""):
    """An invitation or entry link makes a new account and signs the browser into it, so one
    opened from somebody's own session asks them to sign out first rather than replace it."""
    return render(request, "accounts/signed_in_elsewhere.html", {"what": what, "address": address})


def _accept_as_guardian(request, inv):
    """§2.4, FR-10: the invitation for a minor is completed by the guardian at
    `inv.guardian_email`. An existing account with that address signs in first; a new one is
    created here in the `guardian` category. The minor's own account is created read-only with
    the invitation's address as its sign-in."""
    from .guardian import link_guardian
    from .services import admit_from_invitation, apply_callsign

    existing = User.objects.by_address(inv.guardian_email, confirmed_only=True).first()
    if existing and (not request.user.is_authenticated or request.user.pk != existing.pk):
        return render(
            request,
            "accounts/invitation_guardian_signin.html",
            {"invitation": inv, "guardian": existing},
        )
    if not existing and request.user.is_authenticated:
        return signed_in_elsewhere(request, "invitation", inv.guardian_email)
    if not inv.opened_at:
        inv.opened_at = timezone.now()
        inv.save(update_fields=["opened_at"])
    form = GuardianAcceptForm(
        request.POST or None,
        guardian_exists=existing is not None,
        guardian_email=inv.guardian_email,
        initial={"minor_email": inv.email},
        lookup_url=reverse("invitation_names", args=[inv.token]),
    )
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        guardian = existing
        own = (d.get("minor_email") or "").lower()
        # The officer vouched for the invitation's address; one the guardian typed instead is
        # proved by its own mailbox before it signs in, or a typo would hand a stranger the
        # password reset. Club mail goes to it meanwhile: the guardian typing it is their own
        # approval (A65).
        vouched = own == inv.email.lower()
        try:
            with transaction.atomic():  # the guardian's new account goes with it if this fails
                if guardian is None:
                    guardian = User.objects.create_user(
                        email=inv.guardian_email,
                        password=d["guardian_password1"],
                        first_name=d["guardian_first_name"],
                        last_name=d["guardian_last_name"],
                        cell_phone=d["guardian_phone"],
                        category=guardian_category(),
                        groups=["member"],
                    )
                    record(
                        guardian, "account.guardian_created", guardian, after={"invitation": inv.pk}
                    )
                minor = admit_from_invitation(
                    inv,
                    d["password1"],
                    email=own,  # a minor may hold none: the guardians are reached instead (FR-70)
                    first_name=d["first_name"],
                    middle_name=d["middle_name"],
                    last_name=d["last_name"],
                    preferred_name=d["preferred_name"],
                    callsign="",
                    cell_phone=d["cell_phone"],
                    confirmed=vouched,
                )
        except InvitationUsed:
            return render(
                request, "accounts/invitation_invalid.html", {"invitation": inv}, status=410
            )
        except (AddressInUse, NeedsMailbox):  # the form refuses a held address; this is a race
            taken = own if own else inv.guardian_email
            form.add_error(
                None,
                f"There is already an account for {taken}. Sign in instead, or ask a club "
                "officer if you cannot get in.",
            )
            return render(
                request,
                "accounts/accept_invitation_guardian.html",
                {"form": form, "invitation": inv, "guardian": existing},
            )
        link_guardian(guardian, minor, guardian, d["relationship"])
        if own and not vouched:  # the typed address proves itself before it signs in
            from . import addresses

            addresses.send_confirmation(minor, own, f"{request.scheme}://{request.get_host()}")
        if d["callsign"].strip():
            apply_callsign(minor, d["callsign"])
        if not request.user.is_authenticated:
            login(request, guardian, backend="django.contrib.auth.backends.ModelBackend")
        messages.success(
            request,
            f"{minor.display_first}'s account is ready. You act for them from your profile, and "
            + (
                f"they sign in read-only with {minor.email}"
                + ("." if vouched else " once they follow the confirmation link sent to it.")
                if minor.email
                else "everything addressed to them reaches you."
            ),
        )
        return redirect("profile")
    return render(
        request,
        "accounts/accept_invitation_guardian.html",
        {"form": form, "invitation": inv, "guardian": existing},
    )


@require_http_methods(["GET", "POST"])
def accept_invitation(request, token):
    inv = get_object_or_404(Invitation, token=token)
    if not inv.is_valid():
        return render(request, "accounts/invitation_invalid.html", {"invitation": inv}, status=410)
    if inv.is_minor:
        return _accept_as_guardian(request, inv)  # §2.4
    if request.user.is_authenticated:
        return signed_in_elsewhere(request, "invitation", inv.email)
    if not inv.opened_at:
        inv.opened_at = timezone.now()
        inv.save(update_fields=["opened_at"])
    if request.method == "POST":
        form = AcceptForm(request.POST, lookup_url=reverse("invitation_names", args=[token]))
        if form.is_valid():
            d = form.cleaned_data
            try:
                user = admit_from_invitation(
                    inv,
                    d["password1"],
                    # Arriving by the emailed link proves they read that mailbox; arriving by
                    # the copied one proves the officer believed the address.
                    proof=(
                        Address.Proof.MAILBOX
                        if request.GET.get("m") and request.GET.get("m") == inv.mail_token
                        else Address.Proof.VOUCHED
                    ),
                    first_name=d["first_name"],
                    middle_name=d["middle_name"],
                    last_name=d["last_name"],
                    preferred_name=d["preferred_name"],
                    callsign=d["callsign"],  # looked up before the notices (FR-4, FR-16)
                    cell_phone=d["cell_phone"],
                )
            except InvitationUsed:  # a submit made at the same moment completed it
                return render(
                    request, "accounts/invitation_invalid.html", {"invitation": inv}, status=410
                )
            except NeedsMailbox:
                # A member who left comes back only from their own mailbox (FR-125), as through a
                # join link: the address gets the invitation's mailed link, and nothing changes.
                from django.conf import settings as dj

                from apps.comms.services import send

                base = dj.SITE_URL or f"{request.scheme}://{request.get_host()}"
                send(
                    "invitation",
                    None,
                    "account",
                    {
                        "link": f"{base}/me/invite/{inv.token}/?m={inv.mail_token}",
                        "expires": inv.expires_at,
                        "category": inv.category,
                    },
                    to=[inv.email],
                )
                return render(request, "accounts/join_sent.html", {"email": inv.email})
            except AddressInUse:
                # Somebody already has an account at this address, so this invitation cannot
                # make a second one. Say so on the form: it used to reach the person as a
                # Django 500, and left an account behind with no address on it.
                form.add_error(
                    None,
                    f"There is already an account for {inv.email}. "
                    "Sign in instead, or ask a club officer if you cannot get in.",
                )
                return render(
                    request, "accounts/accept_invitation.html", {"form": form, "invitation": inv}
                )
            # A name the FCC spells differently raises the standing "Is this you?" question,
            # which carries the two answers and stays until one is given. Saying the same
            # thing again here as a flash message put two warnings about one fact on the
            # first page a new member ever sees, and INTERFACE.md already says a standing
            # fact is a banner rather than a message, and to say nothing the page says.
            from .mfa import asks_second_step

            if asks_second_step(user):
                # A returning account keeps its enrolled factor; whoever completed the link,
                # the sign-in page still asks for it.
                messages.success(request, "Welcome back. Sign in with your new password.")
                return redirect("account_login")
            login(request, user, backend="django.contrib.auth.backends.ModelBackend")
            messages.success(request, "Welcome. Your account is ready.")
            return redirect("dashboard")
    else:
        form = AcceptForm(lookup_url=reverse("invitation_names", args=[token]))
    return render(request, "accounts/accept_invitation.html", {"form": form, "invitation": inv})


def invitation_names(request, token):
    """FR-4: the name block for the callsign typed so far, for an invitation still open."""
    inv = get_object_or_404(Invitation, token=token)
    if not inv.is_valid():
        raise Http404
    if inv.is_minor:  # the guardian's form, which speaks of the member as "they"
        form = GuardianAcceptForm(initial=request.GET.dict(), guardian_exists=True)
    else:
        form = AcceptForm(initial=request.GET.dict())
    return names_block(request, form)


@login_required
@require_http_methods(["POST"])
def invitation_action(request, pk):
    """FR-3: revoke an unused invitation, or reissue it as a fresh link."""
    if not request.user.may("invite_members"):
        raise Http404
    inv = get_object_or_404(Invitation, pk=pk)
    action = request.POST.get("action")
    if action == "revoke":
        revoke_invitation(request.user, inv)
        messages.success(request, f"Invitation to {inv.email} revoked.")
    elif action == "reissue":
        base = f"{request.scheme}://{request.get_host()}"
        new = reissue_invitation(request.user, inv, base_url=base)
        messages.success(
            request, f"New invitation issued to {new.email}; the old link no longer works."
        )
        return _invitations_page(request, InviteForm(), new)
    else:
        raise Http404
    return redirect("invitations")


@login_required
@require_http_methods(["POST"])
def uls_name_decide(request):
    """FR-16: the member confirms the ULS name is theirs, or refuses and loses the callsign."""
    from .services import decide_uls_name

    outcome = decide_uls_name(request.user, accept=request.POST.get("decision") == "yes")
    if outcome == "name replaced":
        messages.success(request, "Your name now matches the FCC record and comes from ULS.")
    elif outcome == "callsign rejected":
        messages.info(request, "That callsign was not kept. Check it and try again.")
    return redirect("profile")


@login_required
@require_http_methods(["POST"])
def request_closure(request):
    """FR-11: the member closes their own account (No access; retention clock starts)."""
    from django.contrib.auth import logout

    from .services import request_closure as close

    if request.POST.get("confirm") != "yes":
        messages.error(request, "Tick the confirmation to close your account.")
        return redirect("profile_edit")
    close(request.user)
    logout(request)
    messages.info(
        request,
        "Your account is closed. The club keeps its record of you, and the privacy notice says who "
        "can read it.",
    )
    return redirect("account_login")


@require_http_methods(["GET"])
def verify_address(request, token):
    """A member proves one of their own addresses by opening the link sent to it. From then on
    it signs them in as well as their usual address."""
    from . import addresses

    found = addresses.from_token(token)
    if not found:
        return render(request, "accounts/verify_address.html", {"outcome": "invalid"}, status=410)
    user, address = found
    try:
        addresses.mark_confirmed(user, address, proof=Address.Proof.MAILBOX)
        outcome = "done"
    except addresses.AddressInUse:
        outcome = "taken"
    return render(
        request,
        "accounts/verify_address.html",
        {"outcome": outcome, "address": address, "person": user},
    )
