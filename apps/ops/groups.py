"""
Permission levels: a named set of capabilities, and who holds one.

**A level is a Django group**, which is why the code, the configuration and the audit log all
say "group" while every page says "permission level" (§2.1): the reader is told what
the club grants, and the model keeps the framework's own word. Nothing new had to be built to
hold one, and a sysadmin can make another. The groups a fresh installation starts with come from the club's configuration
(`access_groups` in club.yaml); after that they are the club's to change, and an import leaves an
edited group alone unless it is asked to reset.

Reading this module: `sync` writes configuration into groups, `set_groups` is what the pages
use, and `people_who_may` answers "who should be told about this", which used
to be a query against the access ladder.
"""

from __future__ import annotations

from django.contrib.auth.models import Group, Permission
from django.db.models import Q

from .capabilities import APP_LABEL, CODENAMES, LABELS


def capabilities_held(user) -> set[str]:
    """What this account may do **right now**, which is the level its session acts at.

    A sysadmin who has dropped to Faculty Advisor appoints what an advisor appoints; that is
    what acting at a level means (apps.accounts.acting).
    """
    acting = getattr(user, "acting_capabilities", None)
    if acting is not None:
        return set(acting)
    if not user.is_active and not user.is_superuser:
        # Django answers no permissions for a deactivated account, but it keeps its groups and
        # so its rank: read them directly, or an officer would outrank a deactivated advisor.
        return set(
            Permission.objects.filter(
                Q(group__user=user) | Q(user=user), content_type__app_label=APP_LABEL
            ).values_list("codename", flat=True)
        )
    from apps.accounts.acting import full_capabilities

    return full_capabilities(user)


# A member under 18 holds at most the Member level: none above it, and never sysadmin (A37).
# A guardian may reset their ward's password (§2.4), so a ward
# above Member would hand that level to whoever the guardian lets in.
MINOR_LEVELS = frozenset({"provisional", "member"})


def within_minor_levels(user, keys=None) -> bool:
    """Whether an account, or these group keys for it, stay within what a minor may hold."""
    held = set(keys) if keys is not None else {g.name for g in user.groups.all()}
    return not user.is_superuser and held <= MINOR_LEVELS


def assignable_groups(actor, subject=None):
    """The groups this person may put an account into.

    Faculty advisors appoint officers, members and below; officers appoint members and below.
    Written against capabilities rather than a ladder, because a club may invent a group this
    application has never heard of: **a group is yours to grant when everything it grants is
    something you already hold, and it does not hold everything you do.** A proper subset, so
    nobody appoints their own peer, and nobody appoints above themselves.

    **A peer is appointable only by somebody holding `appoint_peers`**: a faculty advisor sets
    category, club position and access, up to their own level. Without it the subset stays proper,
    which is what keeps an officer appointing members and below. Nothing here makes a sysadmin: that
    is a checkbox of its own, and it stays a sysadmin's.

    Given an account, the list also **only goes up** for somebody who cannot lift a suspension:
    an officer promotes Provisional to Member and never demotes; an officer who needs to deny
    an account suspends it. Taking something away
    is an act with a name, a reason and somebody answerable for lifting it (FR-91), not a
    quieter setting of a drop-down.
    """
    mine = capabilities_held(actor)
    theirs = capabilities_held(subject) if subject is not None else set()
    may_lower = subject is None or actor.may("lift_suspension")
    peers = actor.may("appoint_peers")
    out = []
    for group in Group.objects.order_by("name"):
        granted = {p.codename for p in group.permissions.all()}
        if not (granted <= mine if peers else granted < mine):
            continue
        if not may_lower and not theirs <= granted:
            continue  # promotions only
        if subject is not None and subject.under_18 and group.name not in MINOR_LEVELS:
            continue
        out.append(group)
    return out


def may_set_access(actor, subject) -> bool:
    """Whether this person may decide which groups that account is in.

    Two halves, and the second matters as much as the first: you may only change an account at
    or below your own level. Without it an officer could edit the advisor's account and drop
    them to Member, taking the club over by demotion rather than by promotion.

    **At** your own level, rather than below it, for somebody holding `appoint_peers`: an
    advisor may hand the club to a second advisor, and may set their own access, because
    everything they could set is something they already hold. A sysadmin's account stays a
    sysadmin's, and so does the sysadmin checkbox.
    """
    if not actor.may("assign_groups"):
        return False
    at_the_top = actor.is_superuser and getattr(actor, "acting_capabilities", None) is None
    if subject.is_superuser:
        return at_the_top  # a sysadmin's account is a sysadmin's to change
    if subject.pk == actor.pk:
        # Your own access is yours to change when nothing you could set is above what you hold:
        # a sysadmin at the top level, or anyone who may appoint their own peers.
        return at_the_top or actor.may("appoint_peers")
    theirs, mine = capabilities_held(subject), capabilities_held(actor)
    return theirs <= mine if actor.may("appoint_peers") else theirs < mine


def outranks(actor, subject) -> bool:
    """Whether the actor's level is strictly above the subject's: what any act needs that could
    sign in as the subject, or let somebody else do so. A faculty advisor may help a member or an
    officer, never another advisor or a sysadmin, or it would be a way up, as may_set_access
    guards the groups. A sysadmin at the top level outranks everyone but themselves."""
    if subject.pk == actor.pk:
        return False
    if actor.is_superuser and getattr(actor, "acting_capabilities", None) is None:
        return True
    if subject.is_superuser:
        return False
    return capabilities_held(subject) < capabilities_held(actor)


def may_issue_temporary_password(actor, subject) -> bool:
    """A temporary password signs in as the account (FR-7; A24). Every route that issues one
    asks this, except the two for a minor's account, a guardian's reset and the conversion at
    18, which issue one only while the account is within `MINOR_LEVELS`."""
    return actor.may("issue_temporary_password") and outranks(actor, subject)


def sync(configured: list[dict] | None, *, reset: bool = False) -> dict:
    """Give the configured groups the capabilities the configuration says.

    The migrations make the shipped groups before any import runs, so "it already exists" says
    nothing about who chose its capabilities. A group a sysadmin has changed on the Permission
    levels page (it has a `group.capabilities_changed` audit row) keeps what it has, and is named
    when the file differs; `reset` puts the configuration back. Every change is named, so the
    deploy's log says what a level gained or lost. Returns the counts and those lines.
    """
    from .models import AuditLog

    edited = set(
        AuditLog.objects.filter(action="group.capabilities_changed").values_list(
            "after__group", flat=True
        )
    )
    counts: dict = {"created": 0, "updated": 0, "kept": 0, "changes": []}
    for row in configured or []:
        key = str(row.get("key") or "").strip()
        if not key:
            continue
        group, created = Group.objects.get_or_create(name=key)
        wanted = {c for c in (row.get("capabilities") or []) if c in CODENAMES}
        held = {p.codename for p in group.permissions.all()}
        if not created and held == wanted:
            counts["kept"] += 1
            continue
        if not created and key in edited and not reset:
            counts["kept"] += 1
            counts["changes"].append(
                f"{key}: kept, edited in the interface; the file differs ({_diff(held, wanted)})"
            )
            continue
        group.permissions.set(
            Permission.objects.filter(content_type__app_label=APP_LABEL, codename__in=wanted)
        )
        counts["created" if created else "updated"] += 1
        if not created:
            counts["changes"].append(f"{key}: now as the file ({_diff(held, wanted)})")
    return counts


def _diff(held: set[str], wanted: set[str]) -> str:
    parts = []
    if wanted - held:
        parts.append("added " + ", ".join(sorted(wanted - held)))
    if held - wanted:
        parts.append("removed " + ", ".join(sorted(held - wanted)))
    return "; ".join(parts)


def summary_of(
    group_name: str, configured: list[dict] | None = None, added: list[str] | None = None
) -> str:
    """One line saying what a level lets somebody do, in words.

    The page used to offer "Faculty advisor · 16 capabilities", which is a row count from a
    database table and tells a reader nothing. The club's configuration carries a sentence for
    each group it ships; a group invented in the interface gets one built from the capabilities
    it adds to the level below it.
    """
    for row in configured or []:
        if str(row.get("key")) == group_name and row.get("summary"):
            return str(row["summary"])
    things = [LABELS[c][0].lower() + LABELS[c][1:] for c in (added or []) if c in LABELS]
    if not things:
        return "Nothing beyond signing in and seeing your own account."
    if len(things) > 3:
        things = things[:3] + ["more besides"]
    sentence = things[0] if len(things) == 1 else ", ".join(things[:-1]) + ", and " + things[-1]
    return sentence[0].upper() + sentence[1:] + "."


def label_of(group: Group, configured: list[dict] | None = None) -> str:
    """The name a page shows. The configuration carries it; a group made in the interface is
    shown by its own name."""
    for row in configured or []:
        if str(row.get("key")) == group.name:
            return str(row.get("label") or group.name)
    return group.name.replace("_", " ").capitalize()


def set_groups(actor, user, keys: list[str]) -> None:
    """Put an account in exactly these groups. The audit row names both sides, because this is
    the whole of what somebody may do."""
    from apps.ops.audit import record

    if user.under_18 and not within_minor_levels(user, keys):
        raise ValueError("A member under 18 holds at most the Member level.")
    before = sorted(g.name for g in user.groups.all())
    user.groups.set(Group.objects.filter(name__in=keys))
    after = sorted(g.name for g in user.groups.all())
    if before != after:
        record(actor, "groups.changed", user, before={"groups": before}, after={"groups": after})


def people_who_may(codename: str, *, superusers: bool = True):
    """Everyone who holds this capability: through a group, directly, or by being a superuser.

    Used where the application has to write to whoever is responsible for something, which is a
    question about capability rather than about rank. superusers=False leaves out those who hold
    it only by being a superuser, where the answer names people to members (the reminder's
    faculty advisors).
    """
    from apps.accounts.models import User

    holds = Q(
        groups__permissions__codename=codename,
        groups__permissions__content_type__app_label=APP_LABEL,
    ) | Q(
        user_permissions__codename=codename,
        user_permissions__content_type__app_label=APP_LABEL,
    )
    if superusers:
        holds |= Q(is_superuser=True)
    return User.objects.filter(is_active=True).filter(holds).distinct()
