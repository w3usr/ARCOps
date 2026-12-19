"""
Composing and (when allowed) delivering messages.

Every message goes through `compose`, which records it in the outbox first (FR-82); `deliver`
sends it only if email delivery is on (FR-105) and the member's preference allows the category
(FR-71). Nothing else in the application sends mail directly. `render_message` turns a template
key and a context into a subject and body (FR-78); `send` does both in one call.
"""

from __future__ import annotations

from email.utils import formataddr

import html2text
from django.conf import settings as dj
from django.core.mail import EmailMultiAlternatives
from django.template import Context, Template
from django.utils import timezone
from django.utils.html import escape

from apps.ops.config import setting

from .categories import BULK, CONTROLLED
from .defaults import DEFAULTS_BY_KEY
from .models import MessageTemplate, Outbox


def recipient_addresses(user) -> list[str]:
    """Where a message to this person goes: every address of theirs that takes club mail, and
    for a member under 18 their guardians' as well, always (FR-70). A minor with no address of
    their own is reached entirely through the guardians, which is why they need none."""
    from apps.accounts.addresses import for_delivery

    addrs: list[str] = []
    if user.under_18:
        for g in user.guardianships.filter(active=True).select_related("guardian"):
            addrs += recipient_addresses(g.guardian)
    addrs += for_delivery(user)
    return sorted({a.lower() for a in addrs if a})


def email_wanted(user, category: str) -> bool:
    """FR-71: mandatory categories always; controlled ones unless the member switched them off.
    Absence of a preference row means on."""
    if user is None or category not in CONTROLLED:
        return True
    pref = user.notification_preferences.filter(category=category).first()
    return True if pref is None else bool(pref.email)


def _plain_text(body_html: str) -> str:
    """The text alternative. Wrapping is off because html2text's default breaks a long URL
    across lines, which leaves the text-only reader with a link they cannot follow."""
    converter = html2text.HTML2Text()
    converter.body_width = 0
    return converter.handle(body_html)


def _for_a_minor(user, subject: str, body_html: str) -> tuple[str, str]:
    """A minor's message goes to their guardians too (FR-70), written to the minor. A guardian
    who is also a member could not tell it from their own, so the subject and the first line say
    whose it is (addendum A41). Here, not in delivery, so the outbox, My
    messages and the browser push read the same."""
    first = escape(user.display_first)
    line = (
        f"<p>This message is for <strong>{escape(user.full_name)}</strong> (under 18) and goes to "
        f"{first}'s guardians as well.</p>"
    )
    return f"[For {user.short_name}] {subject}", line + body_html


def compose(
    user,
    category: str,
    subject: str,
    body_html: str,
    deliver_now: bool = True,
    to: list[str] | None = None,
    link: str = "",
) -> Outbox:
    """Record a message for `user` (or for bare addresses `to` when there is no account yet,
    as with an invitation) and deliver it if allowed."""
    if to is None:
        to = recipient_addresses(user) if user else []
        if user and user.under_18 and user.guardianships.filter(active=True).exists():
            subject, body_html = _for_a_minor(user, subject, body_html)
    msg = Outbox.objects.create(
        user=user,
        to_addresses=to,
        category=category,
        subject=subject[:200],
        link=link[:500],
        body_html=body_html,
        body_text=_plain_text(body_html),
    )
    if deliver_now:
        deliver(msg)
    return msg


def _small_print(msg: Outbox | None) -> str:
    """The lines under every message, and the extra ones bulk mail carries. Mail the sign-in
    library sends has no Outbox row (`None`) and is never bulk.

    **Two links, and neither can do the other's job.** *Your notification settings* is one URL,
    the same in every message to every member, behind sign-in: it is where somebody turns a
    category off and can turn it back on, one link that works for every account. The
    **unsubscribe** on bulk mail is a signed link for that one recipient, because a mail client's
    own Unsubscribe button posts to it with no session, and because an opt-out may not "make the
    recipient take any step other than... visiting a single page on an Internet website" (FTC,
    CAN-SPAM compliance guide). A sign-in page is a step beyond that.

    The club's postal address goes on bulk mail for the same guide's "tell recipients where
    you're located", and is left out entirely when the club has not set one, rather than showing
    a placeholder to members.
    """
    from django.urls import reverse

    from apps.ops.config import accent_color

    site = dj.SITE_URL
    style = f'style="color:{accent_color()};"'
    prefs = f"{site}{reverse('profile_edit')}#notifications"
    lines = [f'Change what reaches you: <a href="{prefs}" {style}>your notification settings</a>.']
    if msg is not None and msg.category in BULK and msg.user is not None:
        from .announce import unsubscribe_token

        stop = f"{site}{reverse('unsubscribe', args=[unsubscribe_token(msg.user, msg.category)])}"
        lines.append(
            f'To stop messages like this one, <a href="{stop}" {style}>unsubscribe</a>; '
            "notices about your own slots and account are unaffected."
        )
        address = str(setting("club.postal_address", "") or "").strip()
        if address:
            lines.append(escape(address))
    return "<br>" + "<br>".join(lines)


def _date_header() -> str:
    """The Date: header, in the club's own time zone.

    Django writes `-0000`, which RFC 5322 defines as "the time was generated on a system that
    may be in a local time zone other than Universal Time and the date-time contains no
    information about the local time zone". A client is then free to show the time in whatever
    zone it likes, and some show UTC: one mailbox stamped a message four hours later than
    another did, for the same message. A real offset says when
    the club sent it.
    """
    from email.utils import format_datetime
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

    name = str(setting("club.timezone", "UTC") or "UTC")
    try:
        zone = ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError):
        zone = ZoneInfo("UTC")
    return format_datetime(timezone.now().astimezone(zone))


def sender() -> str:
    """The club's From: its display name and sending address, quoted, since a name with a comma
    would read as two mailboxes."""
    return formataddr(  # `or`: a value imported empty must not leave a message without a From
        (
            setting("club.sending_display_name") or "Club Operations",
            setting("club.sending_address") or "ops@example.org",
        )
    )


def email_enabled() -> bool:
    return str(setting("defaults.email_delivery", "off")).lower() == "on"


def deliver(msg: Outbox) -> Outbox:
    _push(msg)
    if not email_wanted(msg.user, msg.category):
        msg.state = Outbox.State.SKIPPED
        msg.save(update_fields=["state", "error"])
        return msg
    if not email_enabled():
        msg.state = Outbox.State.NOT_SENT
        msg.save(update_fields=["state", "error"])
        return msg
    if not msg.to_addresses:
        # A member with no address, or a minor with no active guardian and none of their own:
        # nobody was told, and the outbox says so rather than "sent".
        msg.state, msg.error = Outbox.State.FAILED, "No address to send it to."
        msg.save(update_fields=["state", "error"])
        return msg
    reply_to = msg.reply_to or (
        [setting("club.contact_email", "")] if setting("club.contact_email", "") else None
    )
    try:  # from here on, a fault fails this message, never the run delivering the queue
        from_addr = sender()
        small_print = _small_print(msg)
        email = EmailMultiAlternatives(
            msg.subject,
            msg.body_text + _plain_text(small_print),
            from_addr,
            msg.to_addresses,
            reply_to=reply_to,
        )
        email.extra_headers["Date"] = _date_header()
        from .layout import wrap

        email.attach_alternative(wrap(msg.body_html, footer_html=small_print), "text/html")
        if msg.category in BULK and msg.user is not None:
            # FR-81: list mail carries a working unsubscribe, by link and by one-click POST
            from django.urls import reverse

            from .announce import unsubscribe_token

            one_click = f"{dj.SITE_URL}{reverse('unsubscribe', args=[unsubscribe_token(msg.user, msg.category)])}"
            club = setting("club.contact_email", "")
            email.extra_headers["List-Unsubscribe"] = f"<{one_click}>" + (
                f", <mailto:{club}?subject=unsubscribe>" if club else ""
            )
            email.extra_headers["List-Unsubscribe-Post"] = "List-Unsubscribe=One-Click"
        if email.send():
            msg.state, msg.sent_at = Outbox.State.SENT, timezone.now()
        else:
            msg.state, msg.error = Outbox.State.FAILED, "The mail backend sent nothing."
    except Exception as exc:  # noqa: BLE001
        msg.state, msg.error = Outbox.State.FAILED, str(exc)[:500]
    msg.save(update_fields=["state", "sent_at", "error"])
    return msg


def deliver_queued() -> int:
    """The outbox:send job: deliver what a web request queued rather than sent itself (an
    announcement, an event's publication), which for a few hundred members would outlast the
    request. Oldest first; returns how many it took."""
    n = 0
    for pk in list(
        Outbox.objects.filter(state=Outbox.State.QUEUED).order_by("pk").values_list("pk", flat=True)
    ):
        # Claimed by one conditional update, so two runs at once never both send a message. A run
        # killed while sending leaves it "failed": it may or may not have gone, and a gap the
        # outbox shows is better than a second copy nobody sees coming.
        if Outbox.objects.filter(pk=pk, state=Outbox.State.QUEUED).update(
            state=Outbox.State.FAILED, error="Interrupted while sending."
        ):
            msg = Outbox.objects.get(pk=pk)
            msg.error = ""
            deliver(msg)
            n += 1
    return n


def _push(msg: Outbox) -> None:
    """FR-112: the browser copy, best effort, subject and link only."""
    from .push import push_wanted, send_push

    if msg.user is None or not push_wanted(msg.user, msg.category):
        return
    try:
        send_push(msg.user, msg.subject, msg.link or f"{dj.SITE_URL}/me/messages/")
    except Exception as exc:  # noqa: BLE001 - never blocks the email or the copy
        import logging

        logging.getLogger(__name__).warning("push skipped: %s", exc)


# ------------------------------------------------------------------ templates (FR-78) ---


def base_context() -> dict:
    return {
        "club": {
            "name": setting("club.name", "the club"),
            "short_name": setting("club.short_name", "the club"),
            "contact_email": setting("club.contact_email", ""),
        },
        "site_url": dj.SITE_URL,
    }


# What a template may read of a record: the fields a message shows. A sysadmin edits the
# templates, so anything else (a password hash, an address, a flag) reads as empty.
SHOWN = {
    "accounts.user": (
        "first_name",
        "last_name",
        "display_first",
        "short_name",
        "full_name",
        "callsign",
    ),
    "events.event": ("title", "start", "end"),
    "events.slot": ("start", "end"),
}


class _Shown(dict):
    """A record's shown fields; printed whole, it reads as the record does."""

    def __init__(self, fields: dict, text: str):
        super().__init__(fields)
        self.text = text

    def __str__(self) -> str:
        return self.text


def _plain(value):
    """`value` with every record in it replaced by the fields SHOWN of it."""
    from django.db.models import Model, QuerySet

    if isinstance(value, Model):
        fields = SHOWN.get(value._meta.label_lower)
        return _Shown({f: getattr(value, f) for f in fields}, str(value)) if fields else str(value)
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, list | tuple | QuerySet):
        return [_plain(v) for v in value]
    return value


def get_template(key: str) -> MessageTemplate:
    """The row if it exists, else an unsaved instance carrying the shipped default."""
    row = MessageTemplate.objects.filter(key=key).first()
    if row:
        return row
    default = DEFAULTS_BY_KEY.get(key)
    if default is None:
        raise KeyError(f"no message template {key!r}")
    return MessageTemplate(**default)


def render_message(key: str, context: dict | None = None) -> tuple[str, str]:
    """(subject, body_html) for a template key. Bodies are sanitised on save; the render here
    trusts them, so the output is safe to mark as HTML."""
    tpl = get_template(key)
    data = _plain({**base_context(), **(context or {})})
    # The subject is plain text (a mail header, a push title); every page escapes it on display.
    subject = (
        Template(tpl.subject).render(Context(data, autoescape=False)).strip().replace("\n", " ")
    )
    body = Template(tpl.body_html).render(Context(data, autoescape=True))
    return subject, body


def send(
    key: str,
    user,
    category: str,
    context: dict | None = None,
    to=None,
    link: str = "",
    queued: bool = False,
) -> Outbox:
    """Render `key` for `user` and compose it in `category`. `user` is in the context as
    `user`; pass other names in `context`. `link` is the page a browser notification opens
    (FR-112); without one, a message about a slot or an event opens that. `queued` leaves the
    delivery to the outbox:send job, for a request that writes to many people."""
    ctx = {"user": user, **(context or {})}
    subject, body = render_message(key, ctx)
    msg = compose(
        user, category, subject, body, deliver_now=not queued, to=to, link=link or _page_of(ctx)
    )
    if queued:
        msg.state = Outbox.State.QUEUED
        msg.save(update_fields=["state"])
    return msg


def _page_of(ctx: dict) -> str:
    """The slot or event a message is about, as a page; "" when it is about neither. A context's
    own `link` is not read here: some are one-use tokens, which opening would spend."""
    from django.urls import reverse

    from apps.events.models import Event, Slot

    slot, event = ctx.get("slot"), ctx.get("event")
    if isinstance(slot, Slot):
        return dj.SITE_URL + reverse("slot_detail", args=[slot.event.pk, slot.pk])
    if isinstance(event, Event):
        return dj.SITE_URL + reverse("event_detail", args=[event.pk])
    return ""


def seed_templates(reset: bool = False) -> tuple[int, int, int]:
    """Create missing rows from the defaults; refresh unedited ones; keep edited ones unless
    reset. Returns (created, updated, kept)."""
    created = updated = kept = 0
    for d in DEFAULTS_BY_KEY.values():
        row, was_created = MessageTemplate.objects.get_or_create(
            key=d["key"],
            defaults={
                "subject": d["subject"],
                "body_html": d["body_html"],
                "variables": d["variables"],
            },
        )
        if was_created:
            created += 1
            continue
        if row.edited and not reset:
            if row.variables != d["variables"]:
                row.variables = d["variables"]
                row.save(update_fields=["variables"])
            kept += 1
            continue
        changed = (row.subject, row.body_html, row.variables, row.edited) != (
            d["subject"],
            d["body_html"],
            d["variables"],
            False,
        )
        if changed:
            row.subject, row.body_html, row.variables, row.edited = (
                d["subject"],
                d["body_html"],
                d["variables"],
                False,
            )
            row.save()
            updated += 1
    return created, updated, kept
