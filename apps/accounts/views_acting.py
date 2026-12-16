"""The page where somebody changes the level their own session acts at.

Raising the level asks the person to prove who they are, and that proof is the sign-in
library's, not ours: it accepts a password **or a passkey**, whichever the account carries.
So the page holds no password field. Choosing a level that can do more sends the person to
Confirm Access, which offers whatever they have enrolled, and brings them back here to finish
the change. Every raise asks for its own confirmation: one given a moment ago for something
else, such as adding a second factor, does not count (apps.accounts.reauth).
"""

from __future__ import annotations

import time
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods

from apps.ops.audit import record

from .acting import available_views, current_view, raises_privilege, set_view

# The public module of this name is a deprecation shim around the same function; the
# library's own views import it from here.
from .reauth import RAISE, ask, is_confirmed, spend

PENDING = "acting_view_pending"  # the level asked for, while Confirm Access happens
# How long that request stands. Confirming access for something else, and then wandering back to
# this page, should not raise a level nobody asked for a second time.
PENDING_MAX = 300


def _safe_next(request, value: str) -> str:
    """`next` only ever leads back into this site. It arrives in the page's address, so without
    this a link could send a sysadmin elsewhere straight after Confirm Access."""
    if value and url_has_allowed_host_and_scheme(
        value, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return value
    return ""


def _back(wanted: str) -> str:
    """Where Confirm Access returns for a raise: it names the level, so a confirmation given for
    one level never raises the session to another (apps.accounts.reauth)."""
    return f"{reverse('acting_view')}?{urlencode({'raise': wanted})}"


@login_required
@require_http_methods(["GET", "POST"])
def acting_view(request):
    user = request.user
    views = available_views(user)
    if len(views) < 2:
        # Nothing to choose between: either this is not a sysadmin's account, which has no
        # levels at all (§2.1), or it holds one level's worth of capabilities.
        raise Http404

    now = current_view(request)
    pending = request.session.pop(PENDING, None)
    if pending and (request.method != "GET" or time.time() - pending.get("at", 0) > PENDING_MAX):
        pending = None  # a POST supersedes it, and a forgotten one never fires later
    if pending:
        # Back from Confirm Access. The library says whether the person proved who they are;
        # how they proved it, by password or by passkey, is its business and not ours.
        wanted = pending.get("view", "")
        if wanted not in {v["key"] for v in views}:
            raise Http404
        if not is_confirmed(request, RAISE, _back(wanted)):
            record(user, "view.raise_refused", user, before={"from": now}, after={"to": wanted})
            messages.error(request, "That was not confirmed, so the level is unchanged.")
            return redirect("acting_view")
        # Spent on this raise, so the next one asks again and nobody is sysadmin by accident.
        spend(request, RAISE)
        return _raise_to(request, views, now, wanted, pending.get("next") or "")

    if request.method == "POST":
        wanted = request.POST.get("view", "")
        nxt = _safe_next(request, request.POST.get("next", ""))
        if wanted not in {v["key"] for v in views}:
            messages.error(request, "That is not a level your account can act at.")
            return redirect("acting_view")
        if wanted == now:
            return redirect(nxt or "dashboard")

        if raises_privilege(user, now, wanted):
            # Confirmed after an earlier ask for a raise whose return was lost (a forgotten
            # pending request, or this form posted again instead): that ask was this act's.
            if is_confirmed(request, RAISE, _back(wanted)):
                spend(request, RAISE)
                return _raise_to(request, views, now, wanted, nxt)
            request.session[PENDING] = {"view": wanted, "next": nxt, "at": time.time()}
            return redirect(ask(request, RAISE, _back(wanted)))
        else:
            set_view(request, wanted)
            record(user, "view.lowered", user, before={"from": now}, after={"to": wanted})
            messages.success(
                request,
                f"You are acting as {_label(views, wanted)}. What this view cannot do is "
                "refused, not merely hidden.",
            )
        return redirect(nxt or "dashboard")

    rows = [
        {**view, "current": view["key"] == now, "raises": raises_privilege(user, now, view["key"])}
        for view in views
    ]
    return render(
        request,
        "accounts/acting_view.html",
        {"views": rows, "current": now, "next": _safe_next(request, request.GET.get("next", ""))},
    )


def _raise_to(request, views, now, wanted: str, nxt: str):
    """Put the session at a level that can do more, the proof already given."""
    set_view(request, wanted)
    record(request.user, "view.raised", request.user, before={"from": now}, after={"to": wanted})
    messages.success(
        request, f"You are acting as {_label(views, wanted)}. Drop back when you are done."
    )
    return redirect(nxt or "dashboard")


def _label(views, key: str) -> str:
    for view in views:
        if view["key"] == key:
            return view["label"]
    return key
