"""FR-64: the responsible adults accompanying a minor for one slot. The guardian names them
(fresh, from the adults they have named before, or a member by name); captains and officers
edit the designation on the guardian's behalf. An adult takes no seat and is not counted."""

from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from apps.accounts.models import Guardianship, User
from apps.accounts.pick import find_redirect, matches
from apps.ops.audit import record

from .models import ResponsibleAdult, SignUp


def may_designate(viewer, su: SignUp) -> bool:
    real = getattr(viewer, "acting_guardian", None) or viewer
    if viewer.can_captain(su.slot.event):
        return True
    return Guardianship.objects.filter(minor=su.user, guardian=real, active=True).exists()


def previously_named(su: SignUp) -> list[dict]:
    """Adults named before for this minor or for any ward of their guardians, deduplicated."""
    guardians = Guardianship.objects.filter(minor=su.user, active=True).values_list(
        "guardian_id", flat=True
    )
    minors = Guardianship.objects.filter(guardian_id__in=guardians, active=True).values_list(
        "minor_id", flat=True
    )
    seen, out = set(), []
    for a in (
        ResponsibleAdult.objects.filter(signup__user_id__in=list(minors) + [su.user_id])
        .exclude(signup=su)
        .order_by("-id")
    ):
        key = (a.name.lower(), a.email.lower(), a.phone, a.member_id)
        if key in seen:
            continue
        seen.add(key)
        out.append({"name": a.name, "email": a.email, "phone": a.phone, "member_id": a.member_id})
    return out


@login_required
@require_http_methods(["GET", "POST"])
def adults(request, signup_id):
    su = get_object_or_404(
        SignUp.objects.select_related("user", "slot__position__location__event"), pk=signup_id
    )
    if not su.user.under_18 or not may_designate(request.user, su):
        raise Http404
    if request.method == "POST":
        action = request.POST.get("action", "add")
        if action == "remove":
            a = get_object_or_404(ResponsibleAdult, pk=_pk(request.POST.get("adult")), signup=su)
            record(request.user, "responsible_adult.removed", su, before={"name": a.name})
            a.delete()
            messages.success(request, f"{a.name} removed.")
        elif action == "member" and request.POST.get("find"):  # script off
            return find_redirect(request, reverse("signup_adults", args=[su.pk]))
        elif action == "member" and not request.POST.get("member"):
            messages.error(request, "Type part of a name or callsign, then choose who.")
        elif action == "member":
            member = get_object_or_404(User, pk=_pk(request.POST.get("member")), under_18=False)
            if not member.has_access:
                raise Http404
            # The member, linked: their email and phone are not copied here, where the guardian and
            # the slot's other members would read them (FR-67).
            ResponsibleAdult.objects.create(signup=su, name=member.full_name, member=member)
            record(
                request.user,
                "responsible_adult.named",
                su,
                after={"name": member.full_name, "member": member.pk},
            )
            messages.success(request, f"{member.full_name} will accompany {su.user.display_first}.")
        elif action == "pick" and (member := _saved_member(request.POST.get("saved", ""))):
            # a link to the member, never a copy of their details
            ResponsibleAdult.objects.create(signup=su, name=member.full_name, member=member)
            record(request.user, "responsible_adult.named", su, after={"name": member.full_name})
            messages.success(request, f"{member.full_name} will accompany {su.user.display_first}.")
        else:  # typed fresh, or picked from the saved list: "name|email|phone|member_id"
            typed = (
                (request.POST.get("saved", "") + "|||").split("|")[:3]
                if action == "pick"
                else [request.POST.get(k, "") for k in ("name", "email", "phone")]
            )
            name, email, phone = (v.strip() for v in typed)
            if not name or not phone:
                messages.error(request, "A name and a phone number are needed.")
            else:
                ResponsibleAdult.objects.create(
                    signup=su, name=name[:120], email=email[:254], phone=phone[:30]
                )
                record(request.user, "responsible_adult.named", su, after={"name": name})
                messages.success(request, f"{name} will accompany {su.user.display_first}.")
        return redirect("signup_adults", signup_id=su.pk)
    return render(
        request,
        "events/adults.html",
        {
            "su": su,
            "event": su.slot.event,
            "slot": su.slot,
            "adults": list(su.responsible_adults.all()),
            "saved": previously_named(su),
            # with_access(), not every row: an archived or deleted account is no longer somebody
            # who can be named as the adult accompanying a member under 18.
            "pick": _pick(request, User.objects.with_access().filter(under_18=False)),
        },
    )


def _pk(value) -> int | None:
    """A posted id, or None (found nowhere) when it is not a number."""
    return int(value) if value and str(value).isdecimal() else None


def _saved_member(saved: str) -> User | None:
    """The member a saved-list entry links to, while they may still be named."""
    member_id = _pk((saved + "|||").split("|")[3])
    if not member_id:
        return None
    return User.objects.with_access().filter(pk=member_id, under_18=False).first()


def _pick(request, people):
    q = request.GET.get("q", "").strip()
    found, more = matches(people, q)
    return {"q": q, "found": found, "more": more}
