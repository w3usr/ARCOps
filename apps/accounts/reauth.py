"""Confirming it is you, once per act that needs it.

Two things on this site are guarded by Confirm Access: raising a session to Sysadmin, and
reading the station computer password. Both are "every time" rather than "once in a while", so
nobody acts as sysadmin by accident.

The sign-in library's own test, `did_recently_reauthenticate`, is true for five minutes after a
reauthentication and stays true however many guarded things are done in that window. So two
conditions are added here. The latest proof must itself be a **reauthentication** — signing in
is not one, so arriving from the sign-in page never counts, even inside an earlier one's five
minutes — given **after this act asked for it**, so one given for something else (adding a
passkey, say, or the other guarded act) raises nobody to Sysadmin, and it is **spent** by that
act, its ask with it, so the next time anything asks again. Each act keeps its own ask.

Nothing about how somebody proves it belongs here: the library owns that, and Confirm Access
offers a password or a passkey (§2.6).
"""

from __future__ import annotations

import time

from allauth.account.authentication import get_authentication_records
from allauth.account.internal.flows.reauthentication import did_recently_reauthenticate

SPENT = "account.confirmation_spent_at"
ASKED = "account.confirmation_asked_at"  # {act: when it sent the person to confirm}
RAISE, COMPUTER_PASSWORD = "raise", "computer_password"  # the two guarded acts
TWO_FACTOR_OFF = "two_factor_off"  # a session alone must not take the second factor away
OWN_ADDRESSES = "own_addresses"  # where the password reset goes is not a session's to move
OTHERS_ADDRESSES = "others_addresses"  # nor, by an officer's word, on somebody else's account
ACT_FOR_WARD, WARD_PASSWORD = "act_for_ward", "ward_password"  # a guardian's, in person
# An ask left unanswered this long is forgotten, so a confirmation given much later for something
# else cannot complete it (the same five minutes a pending raise waits).
ASK_LASTS = 300


def _latest(request):
    """The most recent authentication record, which is what the library's own test reads."""
    records = get_authentication_records(request, request.user)
    return records[-1] if records else None


def is_confirmed(request, act: str) -> bool:
    """Whether this session holds a fresh, unused confirmation given after `act` asked for it."""
    record = _latest(request)
    if not record or not record.get("reauthenticated"):
        return False
    if record.get("at") == request.session.get(SPENT):
        return False
    asked = (request.session.get(ASKED) or {}).get(act)
    if asked is None or not asked <= record.get("at", 0) <= asked + ASK_LASTS:
        return False  # not asked, asked after this confirmation, or asked too long ago
    return did_recently_reauthenticate(request)


def ask(request, act: str) -> None:
    """Note that `act` is sending the person to Confirm Access: only a confirmation given after
    this counts for it, and for no other act."""
    request.session[ASKED] = {**(request.session.get(ASKED) or {}), act: time.time()}


def spend(request, act: str) -> None:
    """Use up the confirmation and `act`'s ask, so the next time anything asks again."""
    record = _latest(request)
    if record:
        request.session[SPENT] = record.get("at")
    request.session[ASKED] = {
        k: v for k, v in (request.session.get(ASKED) or {}).items() if k != act
    }
