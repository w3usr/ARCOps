"""
Slot viability (FR-61 to FR-64), the control operator (FR-63), and the check-in window
(FR-113). Pure functions over a slot and its sign-ups, so the tests are table-driven.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import timedelta

from apps.credentials.services import class_rank, held_agreements, holds, holds_in
from apps.ops.config import setting

ON_AIR_ROLES_DEFAULT = {"operator", "mentor"}


@dataclass
class SlotStatus:
    status: str  # empty | not_viable | viable
    reasons: list[str] = field(default_factory=list)
    control_operator = None  # a User or None
    missing: list[str] = field(default_factory=list)
    below_preferred: str | None = (
        None  # the best class present when under the event's preferred class
    )

    @property
    def needs(self) -> str:
        """What the slot needs, in the roster's words, finishing "the slot …", for every
        reader, captains included (FR-62)."""
        wanted = needs_from_reasons(self.reasons)
        if self.status == "empty" or not wanted:
            return "has nobody in it"
        if len(wanted) > 2:
            return "needs " + ", ".join(wanted[:-1]) + ", and " + wanted[-1]
        return "needs " + " and ".join(wanted)

    @property
    def word(self) -> str:
        """The roster cell's word for this state: Open, Needs …, or Covered."""
        if self.status == "empty":
            return "Open"
        if self.status == "not_viable":
            wanted = needs_from_reasons(self.reasons)
            return "Needs " + (wanted[0] if wanted else "more")
        return "Covered"


def needs_from_reasons(reasons: list[str]) -> list[str]:
    """The evaluation's reasons ("nobody with station access") as what the slot needs
    ("someone with station access"), the way the roster words them."""
    out = []
    for r in reasons:
        if r.startswith("nobody with "):
            out.append("someone with " + r[len("nobody with ") :])
        elif r.endswith("has no responsible adult designated"):
            out.append("a responsible adult for " + r.split(" (under 18)")[0])
        elif r != "no one signed up":
            out.append(r)
    return out


def on_air_roles() -> set[str]:
    roles = setting("slot_roles", []) or []
    s = {r["key"] for r in roles if r.get("on_air")}
    return s or ON_AIR_ROLES_DEFAULT


def rule_for(slot) -> list[dict]:
    """The location's rule, else the club default (FR-51, FR-61); non-operating kinds have
    their own (FR-47)."""
    if slot.kind != "operating":
        kinds = setting("non_operating_slot_kinds", []) or []
        for k in kinds:
            if k["key"] == slot.kind:
                return [{"credential": c} for c in k.get("viability", [])]
        return [{"credential": "station_access"}]
    loc_rule = slot.position.location.viability_rule
    if loc_rule:
        return loc_rule.get("require_all_of", loc_rule) if isinstance(loc_rule, dict) else loc_rule
    return club_rule()


def club_rule() -> list[dict]:
    """The club's default rule for what an operating slot needs (FR-61): what a location
    follows until it is given its own, and what its form starts from."""
    # Stored, as every nested setting is, under its dotted key: read as
    # "viability_rule_default" it was never found, and the list below always applied.
    return setting(
        "viability_rule_default.require_all_of",
        [
            {"credential": "amateur_license", "min_class_from_event": True},
            {"credential": "station_access"},
            {"credential": "it_access"},
        ],
    )


def _credential_word(key: str) -> str:
    """What the club calls this credential, lowercased to sit inside a sentence."""
    from apps.ops.config import setting

    for row in setting("credential_types", []) or []:
        if str(row.get("key")) == key and row.get("label"):
            return str(row["label"]).lower()
    return key.replace("_", " ")


def slot_day(slot):
    """The slot's date where the event is held, the day a credential must be valid on: an evening
    slot west of Greenwich is already the next day in UTC."""
    from .roster import display_zone  # roster imports this module

    return slot.start.astimezone(display_zone(slot.event)).date()


def _satisfied(rule: list[dict], people, slot, held=None) -> tuple[bool, list[str]]:
    """Does this set of people satisfy every requirement? Returns (ok, missing labels).

    `people` is (user, on_air) pairs. Only someone on the air carries the license, since an
    observer's puts nobody on the air; station and IT access, and any credential a club adds,
    are carried by whoever in the slot holds them (FR-122: any role in the slot may carry
    station and IT access). `held` (credentials.held_agreements) spares a query per person.
    """
    on = slot_day(slot)
    missing = []
    for req in rule:
        key = req["credential"]
        carriers = [u for u, on_air in people if on_air or key != "amateur_license"]
        # The event's class is *preferred* (FR-61): any class satisfies the requirement;
        # evaluate() adds a warning when nobody in the slot reaches the preferred class.
        if not any(
            holds_in(held, p.pk, key, on)
            if held is not None and key != "amateur_license"
            else holds(p, key, on, None)
            for p in carriers
        ):
            # The reader sees the club's own word for the credential, not its key. This one
            # list reaches the roster, the slot page, and three confirmation pages.
            missing.append(_credential_word(key))
    return (not missing, missing)


def below_preferred(event, people, on) -> str | None:
    """The best license class present when it is below the event's preferred class, else None."""
    from apps.credentials.services import class_rank

    pref = event.min_license_class
    if not pref:
        return None
    best, best_rank = None, -1
    for p in people:
        if holds(p, "amateur_license", on, None):
            cls = getattr(getattr(p, "license", None), "effective_class", None) or ""
            if class_rank(cls) > best_rank:
                best, best_rank = cls, class_rank(cls)
    if best is not None and best_rank < class_rank(pref):
        return best
    return None


def held_for(slots) -> dict:
    """The credentials of everyone signed up to `slots` (with sign-ups prefetched), in one query,
    for evaluate() to read in place of one query per person per requirement."""
    return held_agreements(su.user_id for s in slots for su in s.signups.all())


def evaluate(slot, signups=None, held=None) -> SlotStatus:
    signups = list(signups if signups is not None else slot.signups.select_related("user").all())
    if not signups:
        return SlotStatus("empty", ["no one signed up"])
    on_air = [s for s in signups if s.role in on_air_roles()]
    # Everyone in the slot counts, with whether they are on the air; outside an operating slot
    # nobody is, so everyone's credentials count alike (FR-47).
    people = [(s.user, slot.kind != "operating" or s in on_air) for s in signups]
    rule = rule_for(slot)
    ok, missing = _satisfied(rule, people, slot, held)
    reasons: list[str] = []
    for label in missing:
        reasons.append(f"nobody with {label}")

    # Minors need their designated responsible adult on the sign-up (FR-64). A guardian named
    # automatically counts only while on the slot, so a cancel warns before it happens (A40).
    here = {s.user_id for s in signups}
    for s in signups:
        if s.user.under_18 and not any(
            not a.automatic or a.member_id in here for a in s.responsible_adults.all()
        ):
            ok = False
            reasons.append(f"{s.user.short_name} (under 18) has no responsible adult designated")

    if not ok:
        return SlotStatus("not_viable", reasons, missing=missing)

    # A slot that can run is Covered, whoever it depends on: no "depends on one person" state
    # (A28).
    low = below_preferred(slot.event, [u for u, air in people if air], slot_day(slot))
    status = SlotStatus("viable", [f"below preferred class ({low})"] if low else [])
    if low:
        status.below_preferred = low
    status.control_operator = control_operator(slot, on_air)
    return status


def may_control(slot, signup) -> bool:
    """FR-63: who can be a slot's control operator: someone signed up in one of the club's
    on-air roles who holds a valid amateur license on the slot's date. The captain's choice is
    held to the same test as the default."""
    return (
        signup.role in on_air_roles()
        and getattr(signup.user, "license", None) is not None
        and holds(signup.user, "amateur_license", slot_day(slot))
    )


def control_operator(slot, on_air_signups):
    """FR-63: the captain's choice while it still qualifies, else the highest-class valid
    licensee in an on-air role. A choice who has left the slot or whose license has lapsed
    falls back to the rule rather than being named."""
    if slot.kind != "operating":
        return None
    if slot.control_operator_id:
        chosen = next((s for s in on_air_signups if s.user_id == slot.control_operator_id), None)
        if chosen and may_control(slot, chosen):
            return chosen.user
    best, best_rank = None, -1
    for s in on_air_signups:
        if not may_control(slot, s):
            continue
        rank = class_rank(s.user.license.effective_class)
        if rank > best_rank:
            best, best_rank = s.user, rank
    return best


def checkin_opens(slot):
    """FR-113: when check-in opens for `slot`, the event's own minutes before its start, or the
    club's when the event has none (0 is an event's own: it opens at the start)."""
    minutes = slot.event.checkin_opens_minutes_before
    if minutes is None:
        minutes = int(setting("defaults.checkin_opens_minutes_before", 30))
    return slot.start - timedelta(minutes=minutes)


def checkin_window_open(slot, now) -> bool:
    """FR-113: from when check-in opens until the slot ends, while the event can still run: an
    event completed early or canceled keeps its sign-ups, but its slots do not run (FR-44)."""
    if slot.event.state in slot.event.NOT_RUNNING:
        return False
    return checkin_opens(slot) <= now <= slot.end


def checkin_ready(signups, now) -> list:
    """The sign-ups (in start order) to offer Check in for now: inside the window, not checked in,
    and not a later slot of a run an earlier one checks in with the same tap (A42)."""
    ready: list = []
    covered: set = set()
    for s in signups:
        if s.pk in covered or s.checked_in_at or not checkin_window_open(s.slot, now):
            continue
        ready.append(s)
        covered.update(r.pk for r in s.checkin_run())
    return ready


def would_break(slot, without_signup) -> SlotStatus | None:
    """FR-111/FR-56: what the slot would look like if this sign-up left; None if unchanged."""
    remaining = [s for s in slot.signups.select_related("user").all() if s.pk != without_signup.pk]
    before = evaluate(slot)
    after = evaluate(slot, remaining)
    if before.status == "viable" and after.status in ("not_viable", "empty"):
        return after
    return None
