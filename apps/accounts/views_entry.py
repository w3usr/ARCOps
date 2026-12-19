"""Entry links: the officer's page to make and manage them; the public join, verification, and
mentor-needs pages (FR-119, FR-120, FR-123)."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import cast

from django import forms
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.cache import add_never_cache_headers
from django.views.decorators.http import require_http_methods, require_POST

from apps.events.models import Event
from apps.events.services.mentors import mentor_needs
from apps.ops import when
from apps.ops.audit import record
from apps.ops.config import setting
from apps.ops.forms import NoColon

from . import entry, views_addresses
from .callsign_first import CallsignFirst, names_block
from .consent import PrivacyConsentMixin, consent_field
from .forms import OwnDetails, check_passwords, password_field
from .models import EntryLink, User, validate_callsign


def _base(request) -> str:
    return f"{request.scheme}://{request.get_host()}"


class LinkForm(NoColon, forms.Form):
    label = forms.CharField(
        max_length=80,
        help_text="The course or the organization; recorded on every account that joins.",
    )
    kind = forms.ChoiceField(choices=EntryLink.Kind.choices)
    required_domain = forms.ChoiceField(required=False, label="Required email domain (class links)")
    # The browser's own date box (A35), which sends 2026-11-21 whatever it shows
    expires_at = forms.DateField(
        label="Expires on",
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date", "autocomplete": "off"}),
    )
    cap = forms.IntegerField(
        required=False, min_value=1, max_value=500, label="Cap on accounts (optional)"
    )
    landing_event = forms.ModelChoiceField(
        queryset=Event.objects.none(), required=False, label="Land on this event (optional)"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        domains = entry.trusted_domains()
        self.fields["required_domain"].choices = [("", "None")] + [(d, d) for d in domains]
        self.fields["landing_event"].queryset = Event.objects.exclude(
            state=Event.State.CANCELLED
        ).order_by("-id")

    def clean(self):
        d = super().clean()
        if d.get("kind") == EntryLink.Kind.CLASS and not d.get("required_domain"):
            self.add_error(
                "required_domain",
                "A class link needs a trusted domain; add one to the club configuration if the list is empty.",
            )
        if d.get("expires_at") and d["expires_at"] <= timezone.localdate():
            self.add_error("expires_at", "Choose a date in the future.")
        return d


@login_required
@require_http_methods(["GET", "POST"])
def entry_links(request):
    if not request.user.may("invite_members"):
        raise Http404
    created = None
    form = LinkForm()
    if request.method == "POST":
        form = LinkForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            # The end of the chosen day on the officer's clock, as every other date box reads.
            # Where the clocks go back at midnight that minute happens twice: the later one
            # (fold=1) is the day's end. Nobody typed a time, so there is nothing to refuse.
            end_of_day = datetime.combine(d["expires_at"], datetime.max.time())
            expires = end_of_day.replace(tzinfo=timezone.get_current_timezone(), fold=1)
            created = entry.create_link(
                request.user,
                label=d["label"],
                kind=d["kind"],
                required_domain=d["required_domain"],
                expires_at=expires,
                cap=d["cap"],
                landing_event=d["landing_event"],
            )
            form = LinkForm()
    links = EntryLink.objects.select_related("created_by", "landing_event").all()[:50]
    base = _base(request)
    return render(
        request,
        "accounts/entry_links.html",
        {
            "form": form,
            "links": links,
            "created": created,
            "base": base,
            "created_link": f"{base}/join/{created.token}/" if created else "",
            "verification_days": int(setting("defaults.entry_link_verification_days", 7)),
        },
    )


@login_required
@require_POST
def entry_link_action(request, pk):
    if not request.user.may("invite_members"):
        raise Http404
    link = get_object_or_404(EntryLink, pk=pk)
    action = request.POST.get("action")
    if action == "pause":
        change = {"state": EntryLink.State.PAUSED}
    elif action == "resume":
        change = {"state": EntryLink.State.ACTIVE}
    elif action == "revoke":
        change = {"state": EntryLink.State.REVOKED}
    elif action == "extend":
        change = {"expires_at": max(link.expires_at, timezone.now()) + timedelta(days=30)}
    elif action == "verify_all":
        from .addresses import AddressInUse, GuardianApproves

        n, taken = 0, []
        for u in link.joined.exclude(addresses__confirmed=True).distinct():
            # The same gate as the waiver on one member's page: never your own, only below you.
            if u == request.user or not views_addresses.may_edit(request.user, u):
                continue
            try:
                if not entry.mark_verified(request.user, u):
                    continue  # the address they joined with is no longer on the account
            except AddressInUse:  # one clash must not stop the rest
                taken.append(u.short_name)
                continue
            except GuardianApproves:  # a minor's guardians approve their address (A65)
                continue
            n += 1
        messages.success(request, f"{n} account{'s' if n != 1 else ''} marked verified.")
        if taken:
            messages.warning(
                request,
                f"Not verified, because another account has already confirmed the address: "
                f"{', '.join(taken)}.",
            )
        return redirect("entry_links")
    else:
        raise Http404
    # Only the fields this action changes, and never on a link revoked since it was loaded: a
    # whole save() would write back the state read before a concurrent revoke.
    rows = EntryLink.objects.filter(pk=link.pk)
    if action != "revoke":
        rows = rows.exclude(state=EntryLink.State.REVOKED)
    if not rows.update(**change):
        messages.error(request, f"Link “{link.label}” is revoked; make a new link if you need one.")
        return redirect("entry_links")
    for field, value in change.items():
        setattr(link, field, value)
    record(request.user, f"entry_link.{action}", link)
    messages.success(
        request,
        f"Link “{link.label}”: {action}d."
        if action != "extend"
        else f"Link “{link.label}” now runs to {when.day(link.expires_at)}.",
    )
    return redirect("entry_links")


class JoinForm(OwnDetails, CallsignFirst, PrivacyConsentMixin, forms.Form):
    """The invitation's join form plus the address, the category (class links), and the age question."""

    email = forms.EmailField(label="Email address")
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
    category = forms.ChoiceField(required=False)
    under_18 = forms.BooleanField(required=False, label="I am under 18")
    password1 = password_field("Password", first=True)
    password2 = password_field("Password, again")
    consent = consent_field()

    def __init__(self, *args, link: EntryLink, **kwargs):
        super().__init__(*args, **kwargs)
        self.link = link
        if link.kind == EntryLink.Kind.CLASS:
            cats = [
                c
                for c in (setting("member_categories", []) or [])
                if c.get("key") in ("student", "faculty", "staff")
            ]
            cast(forms.ChoiceField, self.fields["category"]).choices = [
                (c["key"], c["label"]) for c in cats
            ] or [("student", "Student")]
            self.fields["category"].initial = "student"
            self.fields["email"].help_text = f"Your {link.required_domain} address."
        else:
            self.fields.pop("category")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if self.link.required_domain and email.rsplit("@", 1)[-1] != self.link.required_domain:
            raise forms.ValidationError(f"This link is for {self.link.required_domain} addresses.")
        return email

    def clean(self):
        d = super().clean()
        check_passwords(self, "The passwords do not match.")
        return d


def _link_or_page(request, token):
    link = get_object_or_404(EntryLink, token=token)
    why = link.why_closed()
    if why:
        page = render(request, "accounts/join_closed.html", {"link": link, "why": why}, status=410)
        add_never_cache_headers(page)  # a 410 is cacheable: a resumed link must not stay closed
        return link, page
    return link, None


def _address_taken_page(request, link, email):
    """The same page as success; the person is told by email instead."""
    from apps.comms.services import send

    existing = entry.holders_of(email).first()
    if existing:
        send("account.address_in_use", existing, "account")
    return render(request, "accounts/join_sent.html", {"link": link, "email": email})


def join(request, token):
    """A class link goes straight to the form; a community link shows the mentor-needs page first."""
    link, closed = _link_or_page(request, token)
    if closed:
        return closed
    if link.kind == EntryLink.Kind.COMMUNITY:
        return redirect("mentor_needs", token=token)
    return redirect("join_form", token=token)


def mentor_needs_page(request, token):
    link, closed = _link_or_page(request, token)
    if closed:
        return closed
    viewer_is_member = request.user.is_authenticated and request.user.is_member
    return render(
        request,
        "accounts/mentors.html",
        {
            "link": link,
            "needs": mentor_needs(viewer_is_member=viewer_is_member),
            "viewer_is_member": viewer_is_member,
        },
    )


@require_http_methods(["GET", "POST"])
def join_names(request, token):
    """FR-4: the name block for the callsign typed so far, for a link still open."""
    link, closed = _link_or_page(request, token)
    if closed:
        raise Http404
    return names_block(request, JoinForm(link=link, initial=request.GET.dict()))


def join_form(request, token):
    link, closed = _link_or_page(request, token)
    if closed:
        return closed
    if request.user.is_authenticated:
        from .views import signed_in_elsewhere

        return signed_in_elsewhere(request, "link")
    if request.method == "POST":
        form = JoinForm(request.POST, link=link, lookup_url=reverse("join_names", args=[token]))
        if form.is_valid():
            d = form.cleaned_data
            if d.get("under_18"):
                return render(request, "accounts/invitation_minor.html", {"link": link}, status=200)
            from .services import returning_account

            returning, refusal = returning_account(d["email"])
            if returning is not None:
                # A member who left, coming back (FR-125): their record is brought back, never
                # duplicated, but only from their own mailbox. The form proves nothing, since
                # anyone can type an address: it used to bring the account back and sign the
                # browser in with the password typed here. It now sends the
                # account a link, changes nothing, and answers as for any address (FR-120).
                from apps.comms.services import (
                    _for_a_minor,
                    compose,
                    recipient_addresses,
                    render_message,
                )
                from apps.ops.groups import within_minor_levels

                from .addresses import for_delivery, sign_in_addresses

                url = _base(request) + reverse(
                    "return_through", args=[entry.return_token(returning, link)]
                )
                # The link sets a password and signs in, so it goes only to addresses that already
                # sign their owner in: one merely typed into a profile proves nothing. A minor's
                # guardians get it as they would a reset (FR-70; adapter.render_mail).
                to = {a.lower() for a in for_delivery(returning)} & sign_in_addresses(returning)
                guardians: list[User] = []
                if returning.under_18 and within_minor_levels(returning):
                    active = returning.guardianships.filter(active=True).select_related("guardian")
                    guardians = [g.guardian for g in active]
                for g in guardians:
                    to |= set(recipient_addresses(g)) & sign_in_addresses(g)
                subject, body = render_message(
                    "account.returning", {"user": returning, "link": url}
                )
                if guardians:
                    subject, body = _for_a_minor(returning, subject, body)
                compose(returning, "account", subject, body, to=sorted(to))
                return render(
                    request, "accounts/join_sent.html", {"link": link, "email": d["email"]}
                )
            # A community join never confirmed neither stops this one nor hears of it.
            elif refusal or entry.holders_of(d["email"]).exists():
                return _address_taken_page(request, link, d["email"])
            else:
                user = entry.join_through_link(
                    link,
                    email=d["email"],
                    password=d["password1"],
                    category=d.get("category") or "student",
                    base_url=_base(request),
                    first_name=d["first_name"],
                    middle_name=d["middle_name"],
                    last_name=d["last_name"],
                    preferred_name=d["preferred_name"],
                    callsign=d["callsign"].upper().strip(),
                    cell_phone=d["cell_phone"],
                )
                if user is None:  # a submit made at the same moment got there first
                    closed = _link_or_page(request, token)[1]
                    return closed or _address_taken_page(request, link, d["email"])
            if user.callsign:
                from .services import apply_callsign

                call = user.callsign
                user.callsign = ""
                apply_callsign(user, call)  # FR-4, FR-16: lookup, name, or a pending confirmation
            if link.kind == EntryLink.Kind.CLASS:
                login(request, user, backend="django.contrib.auth.backends.ModelBackend")
                messages.success(
                    request,
                    f"Welcome. Confirm your address from the email we sent within {entry.verification_days()} days.",
                )
                if link.landing_event_id:
                    return redirect("event_detail", pk=link.landing_event_id)
                return redirect("event_list")
            return render(request, "accounts/join_sent.html", {"link": link, "email": d["email"]})
    else:
        form = JoinForm(link=link, lookup_url=reverse("join_names", args=[token]))
    return render(request, "accounts/join.html", {"form": form, "link": link})


def return_through(request, token):
    """A former member coming back through a join link, from the link mailed to their own
    address (FR-120, FR-125): they choose a password here, and the record they
    had is brought back with the link's own rules. A spent, altered or old link changes nothing."""
    from django.contrib.auth.forms import SetPasswordForm

    from .services import bring_back

    found = entry.from_return_token(token)
    if not found:
        return render(request, "accounts/verify_result.html", {"outcome": "invalid"}, status=410)
    user, link = found
    # Revoked or paused by an officer: closed to everyone. Its expiry and cap only count new joins,
    # so a return link mailed while it was open still works past them.
    if link.state in (link.State.REVOKED, link.State.PAUSED) and (why := link.why_closed()):
        page = render(request, "accounts/join_closed.html", {"link": link, "why": why}, status=410)
        add_never_cache_headers(page)
        return page
    form = SetPasswordForm(user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        # Their own act from their own mailbox: whoever made the link did nothing here.
        user = bring_back(user, user, form.cleaned_data["new_password1"], reviewed=False)
        entry.returned_through(link, user)
        if user.is_provisional:  # never admitted: back in the officers' review queue (FR-121)
            entry.notify_officers_of_provisional(user, _base(request))
        from .mfa import asks_second_step

        if asks_second_step(user):
            # The mailbox brought them back; the second factor they enrolled still signs them in.
            messages.success(request, "Welcome back. Sign in with your new password to continue.")
            return redirect("account_login")
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        messages.success(request, "Welcome back. Your record is as you left it.")
        if link.landing_event_id:
            return redirect("event_detail", pk=link.landing_event_id)
        return redirect("event_list")
    return render(request, "accounts/return.html", {"form": form, "person": user, "link": link})


def verify_email(request, token):
    found = entry.user_from_token(token)
    if not found:
        return render(request, "accounts/verify_result.html", {"outcome": "invalid"}, status=410)
    user, address = found
    from . import addresses as address_book

    if address in address_book.confirmed(user):
        outcome = "already"
    else:
        try:
            outcome = entry.complete_verification(user, _base(request), address)
        except address_book.AddressInUse:  # another account confirmed it first
            outcome = "taken"
    if request.user.is_authenticated and request.user.pk != user.pk:
        pass  # someone else's link opened while signed in: show the result, change nothing else
    elif outcome == "provisional" and not request.user.is_authenticated:
        # Only the first activation of a community account signs in. The link lives a month
        # and is never spent, and this login skips the second factor, so any later visit with
        # it, or anybody it was forwarded to, goes through the sign-in page instead.
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    return render(request, "accounts/verify_result.html", {"outcome": outcome, "person": user})
