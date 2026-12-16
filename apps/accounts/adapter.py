"""allauth adapter: invitation-only signup (FR-1) and the client IP behind a proxy."""

from datetime import timedelta
from email.utils import formataddr

from allauth.account.adapter import DefaultAccountAdapter
from allauth.core import context
from django.conf import settings as dj
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone

from apps.ops.config import setting


def client_ip(request) -> str:
    """The visitor's address, or "" when there is none. gunicorn listens on a unix socket, so
    REMOTE_ADDR is empty; nginx passes the visitor's address, already restored from Cloudflare's
    header by the real-IP snippet, in X-Real-IP. Only nginx can reach the socket, so the header
    is trustworthy here. Used by sign-in's rate limit and a signature's record (FR-22)."""
    for key in ("HTTP_X_REAL_IP", "HTTP_X_FORWARDED_FOR", "REMOTE_ADDR"):
        value = request.META.get(key, "")
        if value:
            return value.split(",")[0].strip()
    return ""


class AccountAdapter(DefaultAccountAdapter):
    def is_open_for_signup(self, request) -> bool:
        # Registration happens through an invitation link (apps.accounts.views.accept_invitation),
        # never through allauth's public signup page.
        return False

    def get_password_change_redirect_url(self, request) -> str:
        """After a forced change (a temporary password, FR-7) the member lands on the home page
        with a welcome; allauth's default left them on the form they had just submitted, which
        read as if nothing had happened. A change made from the profile returns to the profile."""
        if request.session.pop("forced_password_change", False):
            messages.success(
                request, f"Your password is set. Welcome, {request.user.display_first}."
            )
            return reverse("dashboard")
        return reverse("profile")

    def reauthenticate(self, user, password: str) -> bool:
        """Confirm the person at the keyboard knows this account's password, before they add a
        passkey or turn on two-factor.

        The library rebuilds the credentials from what it expects an account to have: its own
        username field, and the primary row in its address table. This installation has neither.
        The account's key is its public identifier, and sign-in addresses are our own rows
        mirrored into the library's table with no primary among them, so the library handed
        Django a password and nothing to look the account up by. Every correct password came
        back as "Incorrect password." The account's own key is the
        credential Django's model backend understands.
        """
        credentials = {"username": str(user.get_username()), "password": password}
        reauth_user = self.authenticate(context.request, **credentials)
        return reauth_user is not None and reauth_user.pk == user.pk

    def get_reauthentication_methods(self, user) -> list[dict]:
        """What Confirm Access offers: a password, and the passkey the page itself carries.

        An authenticator code is a **second** factor for signing in, not a way of saying who you
        are, and the library offers it here only because its list treats every enrolled method
        as interchangeable. That put "Alternative options: Use authenticator app or code" under
        a page that has already established who you are. An authenticator app is used only for
        the second step, and never on a first screen: a password or a passkey comes first.

        Nobody is shut out by it: every account has a password.

        **The passkey stays in this list**, and is taken out of what the page draws instead
        (`apps.accounts.views_mfa.ConfirmAccessView`). The library's own webauthn view refuses
        any path that is not an advertised method, so dropping it here let the browser raise its
        prompt and then bounced the credential back to the password page without checking it,
        reported as "Passkey authentication is not working here". What this list
        means to the library is *which pages may confirm*; what a page shows is the template's
        business.
        """
        return [
            m
            for m in super().get_reauthentication_methods(user)
            if m["id"] != "mfa_reauthenticate"  # the authenticator code, and it alone
        ]

    def get_login_stages(self) -> list[str]:
        """The steps between a correct password and a signed-in session.

        The shipped list asks for a second factor whenever an account holds any enrolled
        authenticator, which counts a passkey as one. Ours asks when the person turned two-step
        verification on, or when the club requires it of their level (apps.accounts.mfa).
        """
        return [
            "apps.accounts.mfa.TwoFactorStage"
            if stage == "allauth.mfa.stages.AuthenticateStage"
            else stage
            for stage in super().get_login_stages()
        ]

    def pre_authenticate(self, request, **credentials) -> None:
        """FR-99, TR-18: repeated failed sign-ins lock the account (`ACCOUNT_RATE_LIMITS`), and
        its owner is told."""
        try:
            super().pre_authenticate(request, **credentials)
        except ValidationError:
            _tell_the_owner(
                request,
                self._get_login_attempts_cache_key(request, **credentials),
                credentials.get("email", ""),
            )
            raise

    def pre_login(self, request, user, **kwargs):
        """The library's table is brought up to date when an address changes, not when a class
        link's window closes, so an address that window vouched for could keep signing its
        joiner in. Signing in checks the rule itself, and the table catches up."""
        from .addresses import mirror, sign_in_addresses

        email = (kwargs.get("email") or "").lower()
        if email and email not in sign_in_addresses(user):
            # shortcut: allauth's internal stagekit (pinned 65.22.1); check it on an upgrade.
            from allauth.account.internal.stagekit import clear_login
            from django.http import HttpResponseRedirect

            mirror(user)
            clear_login(request)
            messages.error(
                request, "That address no longer signs you in. Use an address you have confirmed."
            )
            return HttpResponseRedirect(reverse("account_login"))
        return super().pre_login(request, user, **kwargs)

    def _get_login_attempts_cache_key(self, request, **credentials) -> str:
        """The per-account lock is per account. The library's key starts with the request's host,
        which the client writes (Host, X-Forwarded-Host), so each spelling of it was a fresh
        budget of guesses; an installation is one site, so the address alone is the key."""
        return credentials.get("email", credentials.get("username", "")).lower()

    def get_client_ip(self, request) -> str:
        """allauth's rate limiter (TR-18) keys on the client IP and refuses the request when it
        cannot find one, so an unknown address is a sentinel here."""
        return client_ip(request) or "0.0.0.0"  # noqa: S104 - "unknown", never a bind address

    # allauth sends its own mail (password reset, address confirmation) outside the club's
    # composer, so it took Django's default sender "webmaster@localhost" and a "[host] …"
    # subject. It now uses the club's sending address and display name (FR-69, FR-105), and the
    # subject stands on its own.

    def get_from_email(self) -> str:
        return formataddr(
            (
                setting("club.sending_display_name", "Club Operations"),
                setting("club.sending_address", "ops@example.org"),
            )
        )

    def format_email_subject(self, subject: str) -> str:
        return subject

    def render_mail(self, template_prefix, email, context, headers=None):
        """The club's names for the templates, a table-drawn button for the reset link, and the
        site's one mail layout around the HTML part (apps.comms.layout), with the Date header and
        the small print every other message gets in deliver()."""
        from apps.comms.layout import button, wrap
        from apps.comms.services import _date_header, _plain_text, _small_print

        context = {
            **context,
            "club_name": setting("club.name", "the club"),
            "club_short": setting("club.short_name", "the club"),
            "club_contact": setting("club.contact_email", ""),
        }
        if context.get("password_reset_url"):
            context["reset_button"] = button(context["password_reset_url"], "Reset my password")
        msg = super().render_mail(template_prefix, email, context, headers)
        msg.extra_headers["Date"] = _date_header()
        small_print = _small_print(None)
        msg.body += _plain_text(small_print)
        alts = getattr(msg, "alternatives", None) or []
        for i, alt in enumerate(alts):
            content, mimetype = (alt.content, alt.mimetype) if hasattr(alt, "content") else alt
            if mimetype == "text/html":
                html = wrap(content, footer_html=small_print)
                alts[i] = type(alt)(html, mimetype) if hasattr(alt, "content") else (html, mimetype)
        # The club's own path, which this mail does not take: a minor is never written to
        # without the guardians (FR-70), and a reply goes to the club (FR-69).
        # Not a reset link for a ward above Member, though: it would hand the guardian that level,
        # which acting for the ward does not (guardian._may_act_for). The minor still gets it.
        ward = context.get("user")
        guardians = _guardian_addresses(ward)
        if guardians and context.get("password_reset_url"):
            from apps.ops.groups import within_minor_levels

            guardians = guardians if within_minor_levels(ward) else []
        msg.to = sorted({*msg.to, *guardians})
        if setting("club.contact_email", ""):
            msg.reply_to = [setting("club.contact_email", "")]
        return msg

    def send_mail(self, template_prefix, email, context_):
        """Send as the library does, then file a copy in the person's messages (FR-82). The copy
        leaves the link out: officers read the outbox, and a reset link there would open the
        account. Mail to an address with no account is filed nowhere."""
        from django.contrib.sites.shortcuts import get_current_site
        from django.utils import timezone
        from django.utils.html import escape

        from apps.comms.models import Outbox
        from apps.comms.services import compose

        request = context.request
        ctx = {"request": request, "email": email, "current_site": get_current_site(request)}
        msg = self.render_mail(template_prefix, email, {**ctx, **context_})
        sent = msg.send()  # 0 while club mail is switched off (GatedSMTPBackend)
        user = context_.get("user")
        if user is None or not getattr(user, "pk", None):
            return
        kind = "security" if "password_reset" in template_prefix else "account"
        filed = compose(
            user,
            kind,
            msg.subject,
            f"<p>Sent to {escape(', '.join(msg.to))}. Its link is not kept here, so it works only "
            "from the email itself. If you did not ask for it, nothing changes unless the link is "
            "used.</p>",
            deliver_now=False,
            to=list(msg.to),
        )
        filed.state = Outbox.State.SENT if sent else Outbox.State.NOT_SENT
        filed.sent_at, filed.reply_to = (timezone.now() if sent else None), msg.reply_to
        filed.save(update_fields=["state", "sent_at", "reply_to"])


def _guardian_addresses(user) -> list[str]:
    """Where a minor's guardians take club mail; nothing for anyone else."""
    if user is None or not getattr(user, "under_18", False):
        return []
    from apps.comms.services import recipient_addresses

    return [
        a
        for g in user.guardianships.filter(active=True).select_related("guardian")
        for a in recipient_addresses(g.guardian)
    ]


def _tell_the_owner(request, cache_key: str, address: str) -> None:
    """A lockout notice, once per lockout. Only the account's own limit (`/key`) locks it; the
    per-address one stops whoever is typing, whichever account they try, and tells nobody."""
    # shortcut: allauth's internal rate-limit module (pinned 65.22.1); check it on an upgrade.
    from allauth.core.internal import ratelimit

    from apps.comms.services import send
    from apps.ops.audit import record
    from apps.ops.models import AuditLog

    from .models import User

    own = ",".join(
        r for r in dj.ACCOUNT_RATE_LIMITS["login_failed"].split(",") if r.endswith("/key")
    )
    if not own or ratelimit.consume(
        request,
        app="allauth.account",
        action="login_failed",
        config={"login_failed": own},
        key=cache_key,
        dry_run=True,
    ):
        return  # the account's own limit is not what refused
    user = User.objects.by_address(address).first() if address else None
    if user is None or not user.has_access:
        return
    seconds = ratelimit.parse_rates(own)[0].duration
    if AuditLog.objects.filter(
        action="account.locked_out",
        subject_type="User",
        subject_id=str(user.pk),
        at__gte=timezone.now() - timedelta(seconds=seconds),
    ).exists():
        return  # told already for this lockout
    record(None, "account.locked_out", user)
    send(
        "account.locked_out",
        user,
        "security",
        {
            "minutes": round(seconds / 60),
            "reset_link": dj.SITE_URL + reverse("account_reset_password"),
        },
        # Mail and push wait for outbox:send: sent here, a locked-out answer took visibly longer
        # for an address that has an account than for one that has none.
        queued=True,
    )
