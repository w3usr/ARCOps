"""
Browser notifications (FR-112, TR-7): web push with VAPID keys held in the server env file.

Every message that would reach a member by email under their preferences is also pushed to each
of their subscribed devices, mandatory categories included. The payload carries the subject and
a link only, never the body: a notification is not the place for a password or a phone number.
Delivery is best effort: a failed push is logged, counted on the subscription, never retried,
and never blocks the email or the in-application copy. A 404 or 410 from the push service
means the browser dropped the subscription, so the row is deleted.
"""

from __future__ import annotations

import json
import logging
import zlib

from django.conf import settings

log = logging.getLogger(__name__)


def configured() -> bool:
    return bool(
        getattr(settings, "VAPID_PUBLIC_KEY", "") and getattr(settings, "VAPID_PRIVATE_KEY", "")
    )


def push_wanted(user, category: str) -> bool:
    from .categories import CONTROLLED

    if user is None or not getattr(user, "push_enabled", True):
        return False
    if category not in CONTROLLED:
        return True
    pref = user.notification_preferences.filter(category=category).first()
    return True if pref is None else bool(pref.push)


def send_push(user, title: str, url: str = "/") -> int:
    """Push `title` to each of the user's devices. Returns the number delivered."""
    if not configured() or user is None:
        return 0
    from django.utils import timezone

    try:
        from pywebpush import WebPushException, webpush
    except ImportError:  # pragma: no cover - dependency pinned
        log.warning("pywebpush not installed; push skipped")
        return 0
    from apps.ops.config import branding, setting

    short = str(setting("club.short_name", "") or "")
    shown = f"{short}: {title}" if short and not title.startswith(short) else title
    icon = branding().get("apple_touch_icon") or branding().get("logo")
    payload = json.dumps(
        {
            "title": shown[:120],
            "body": "",
            "url": url,
            "icon": icon or "",  # branding() gives URLs already
            # crc32, not hash(): hash() differs per process, so the same title would not replace
            "tag": f"{short}-{zlib.crc32(title.encode()) % 100000}",
        }
    )
    claims = {"sub": f"mailto:{getattr(settings, 'VAPID_CLAIMS_EMAIL', '') or 'ops@example.org'}"}
    delivered = 0
    for sub in list(user.push_subscriptions.all()):
        info = {"endpoint": sub.endpoint, "keys": {"p256dh": sub.p256dh, "auth": sub.auth}}
        try:
            webpush(
                subscription_info=info,
                data=payload,
                vapid_private_key=settings.VAPID_PRIVATE_KEY,
                vapid_claims=dict(claims),
                ttl=6 * 3600,
                timeout=10,
            )
            sub.last_success, sub.failures = timezone.now(), 0
            sub.save(update_fields=["last_success", "failures"])
            delivered += 1
        except WebPushException as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            if status in (404, 410):
                sub.delete()  # the browser unsubscribed
                continue
            if status and 400 <= status < 500:  # the service refused this device, e.g. a stale key
                _failed(sub)
            log.warning("push failed (%s) for %s: %s", status, sub.endpoint[:60], exc)
        except Exception as exc:  # noqa: BLE001
            # Our side or the network (DNS, a timeout): not the device's fault, so not counted;
            # an outage would otherwise drop every member's devices.
            log.warning("push error for %s: %s", sub.endpoint[:60], exc)
    return delivered


MAX_FAILURES = 5


def _failed(sub) -> None:
    """A device that fails five sends in a row, with no success between, is dropped: a stale key
    answers 403 forever, and every message would keep paying for it. The member can turn
    notifications on again from that browser."""
    sub.failures += 1
    if sub.failures >= MAX_FAILURES:
        sub.delete()
    else:
        sub.save(update_fields=["failures"])
