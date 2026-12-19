"""
The controls that change the addresses on an account, shared by the member's own profile and an
officer's view of someone else.

Both pages post to their own URL and hand the request here, so an address behaves the same
whoever is looking at it. The rules live in `apps.accounts.addresses`; this module is the part
that reads a form and says what happened.
"""

from __future__ import annotations

from django.contrib import messages
from django.shortcuts import redirect

from apps.ops.groups import outranks

from . import addresses, reauth
from .models import Address, User

# A confirmed address may only have been vouched for when the account was made. Its owner can
# still prove it from the mailbox, which the station and computer agreements ask for (FR-27);
# only an address already proved has nothing left to send.
PROVED = (Address.Proof.MAILBOX, Address.Proof.OFFICER)

ACTIONS = (
    "address_add",
    "address_remove",
    "address_delivery",
    "address_confirm",
    "address_unconfirm",
    "address_send_link",
)


def may_edit(actor: User, subject: User) -> bool:
    """A member holds their own addresses; an officer can add one and confirm one, because
    somebody has to be able to help a member who has lost the mailbox they signed up with. A
    confirmed address receives the password reset, so only on an account below the officer's own
    level: on a peer's or a sysadmin's it was a way into that account."""
    return actor.pk == subject.pk or (
        actor.may("manage_member_addresses") and outranks(actor, subject)
    )


def may_correct(actor: User, subject: User) -> bool:
    """Whether this person may take an address, its confirmation, or its club mail off somebody
    else's account.

    An officer may not stop an address signing a member in, or turn off their club mail; a
    member adjusts their own mail settings. An officer who needs to shut an account out suspends it,
    where the act is named, reasoned and lifted by somebody answerable for it (FR-91).
    """
    return actor.pk == subject.pk or (
        actor.may("correct_member_addresses") and outranks(actor, subject)
    )  # taking a sysadmin's address off could shut them out


def handle(request, subject: User):
    """Act on an address control. Returns whether this request was one, so the page can fall
    through to its own form when it was not, or the redirect to Confirm Access when adding or
    taking off one's own address needs it first."""
    action = request.POST.get("action", "")
    if action not in ACTIONS:
        return False
    actor = request.user
    if not may_edit(actor, subject):
        messages.error(request, "You cannot change the addresses on that account.")
        return True
    is_self = actor.pk == subject.pk
    who = "you" if is_self else subject.display_first
    address = request.POST.get("address", "").strip().lower()
    base_url = f"{request.scheme}://{request.get_host()}"
    # A minor posts nothing of their own, so here it is an officer, and the guardians approve.
    for_guardians = addresses.guardians_approve(subject) and not getattr(
        request, "acting_guardian", None
    )

    # A confirmed address receives the password reset, so a session left open on a shared
    # computer must not be able to move it: the person confirms it is them first. A guardian
    # acting for a ward is answered for by their own sign-in, and has no ward's password to give.
    guarded = action in ("address_add", "address_remove") and is_self
    if guarded and getattr(request, "acting_guardian", None) is None:
        if not reauth.is_confirmed(request, reauth.OWN_ADDRESSES, request.path):
            messages.info(request, "Confirm it is you, then make the change again.")
            return redirect(reauth.ask(request, reauth.OWN_ADDRESSES, request.path))
        reauth.spend(request, reauth.OWN_ADDRESSES)

    if action == "address_add":
        if not address:
            messages.error(request, "Type the address you want to add.")
        elif not addresses.is_address(address):
            messages.error(request, f"{address} is not an email address.")
        elif address in {a.address for a in addresses.on_file(subject)}:
            messages.info(request, f"{address} is already on the account.")
        else:
            try:
                addresses.add(subject, address, actor=actor, delivery=not for_guardians)
            except addresses.AddressInUse as exc:
                messages.error(request, str(exc))
            else:
                if for_guardians:
                    _ask_the_guardians(subject, address, actor)
                    messages.success(
                        request,
                        f"{address} is on {who}'s account, receiving nothing and signing nobody "
                        "in. Their guardians are asked to approve it.",
                    )
                    return True
                addresses.send_confirmation(subject, address, base_url)
                messages.success(
                    request,
                    f"{address} is on the account. A confirmation link is on its way to it; "
                    f"until {who} open{'' if is_self else 's'} that link it receives club mail "
                    "without signing anyone in.",
                )
        return True

    if action in ("address_remove", "address_delivery") and not may_correct(actor, subject):
        messages.error(
            request,
            "A member sets their own club mail and takes their own addresses off. To shut an "
            "account out, suspend it.",
        )
        return True

    if action == "address_remove":
        try:
            addresses.remove(subject, address, actor)
        except addresses.LastAddress as exc:
            messages.error(request, str(exc))
        else:
            messages.success(request, f"{address} is off the account.")
        return True

    if action == "address_delivery":
        row = subject.addresses.filter(address__iexact=address).first()
        if row is None:
            messages.error(request, "That address is not on the account.")
        elif for_guardians and not row.confirmed and not row.delivery:
            # Club mail to it waits for a guardian's approval, as signing in does (A65).
            messages.error(
                request,
                f"A guardian approves an address on {who}'s account by sending it the "
                "confirmation link.",
            )
        elif row.delivery and len([a for a in addresses.on_file(subject) if a.delivery]) == 1:
            # A warning, not a problem: nothing went wrong, the switch stays as it is.
            messages.warning(
                request,
                "Club mail has to reach at least one address. Turn another one on first.",
            )
        else:
            row.delivery = not row.delivery
            row.save(update_fields=["delivery"])
            state = "goes to" if row.delivery else "no longer goes to"
            messages.success(request, f"Club mail {state} {address}.")
        return True

    if action == "address_confirm":
        if is_self:  # proving your own address means opening the link sent to it
            messages.error(request, "Open the link sent to that address to confirm it.")
            return True
        if address not in {a.address for a in addresses.on_file(subject)}:
            messages.error(request, "That address is not on the account.")
            return True
        try:
            addresses.mark_confirmed(subject, address, actor)
        except (addresses.AddressInUse, addresses.GuardianApproves) as exc:
            messages.error(request, str(exc))
        else:
            messages.success(request, f"{address} is confirmed; {who} can sign in with it.")
        return True

    if action == "address_unconfirm":
        if not may_correct(actor, subject) or is_self:
            messages.error(
                request,
                "Taking an address's confirmation away is a sysadmin's. To shut an account out, "
                "suspend it.",
            )
        elif len(addresses.confirmed(subject)) == 1 and address in addresses.confirmed(subject):
            messages.error(
                request,
                "That is the only confirmed address on the account, so it is the only way in.",
            )
        else:
            addresses.unconfirm(subject, address, actor)
            messages.success(request, f"{address} no longer signs this member in.")
        return True

    if action == "address_send_link":
        if for_guardians:
            messages.error(request, f"A guardian sends the link to an address on {who}'s account.")
        elif address not in {a.address for a in addresses.on_file(subject)}:
            messages.error(request, "That address is not on the account.")
        elif Address.objects.filter(
            user=subject, address__iexact=address, confirmed=True, proof__in=PROVED
        ).exists():
            messages.info(request, f"{address} is already proved.")
        else:
            addresses.send_confirmation(subject, address, base_url)
            messages.success(request, f"A confirmation link is on its way to {address}.")
        return True

    return True


def _ask_the_guardians(minor: User, address: str, actor: User) -> None:
    """Each guardian is told, since the address is theirs to approve (A65)."""
    from apps.comms.services import send

    for link in minor.guardianships.filter(active=True).select_related("guardian"):
        send(
            "guardian.approve_address",
            link.guardian,
            "account",
            {"minor": minor, "address": address, "added_by": actor.display_first},
        )
