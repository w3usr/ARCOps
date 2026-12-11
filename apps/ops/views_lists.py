"""The club's own lists, each on a page of its own (requirements addendum A56).

The settings page had them as JSON in a text box: one missing comma refused the save, and the
keys the rest of the application stores were there to be renamed by accident. Here an item has
a name, which can change, and a key made from its first name, which cannot and is never shown.
An item still in use cannot be removed; the page says where it is used.
"""

from __future__ import annotations

from typing import Any

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils.text import slugify
from django.views.decorators.http import require_http_methods

from apps.credentials.services import credential_choices

from .config import set_setting, setting
from .forms import NoColon


def _count(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def _category_uses(key: str) -> list[str]:
    """Where a member category's key is held: the members in it, the agreements shown to it,
    and the event rules and openings limited to it. Empty means it can be removed."""
    from apps.accounts.models import User
    from apps.credentials.models import AgreementDraft, AgreementTemplate
    from apps.events.models import EligibilityRule, Opening

    # JSON lists are searched here, not in the query: SQLite has no JSON `contains`.
    def holding(rows) -> int:
        return sum(key in (r or []) for r in rows)

    members = User.objects.filter(category=key).count()
    agreements = holding(
        AgreementTemplate.objects.filter(is_current=True).values_list("audience", flat=True)
    ) + holding(AgreementDraft.objects.values_list("audience", flat=True))
    events = holding(EligibilityRule.objects.values_list("categories", flat=True)) + holding(
        Opening.objects.values_list("categories", flat=True)
    )
    uses = []
    if members:
        uses.append(_count(members, "member", "members"))
    if agreements:
        uses.append(_count(agreements, "agreement", "agreements"))
    if events:
        uses.append(_count(events, "event rule", "event rules"))
    return uses


def _position_uses(key: str) -> list[str]:
    """The members holding a club position. Empty means it can be removed."""
    from apps.accounts.models import User

    held = sum(key in (p or []) for p in User.objects.values_list("club_positions", flat=True))
    return [_count(held, "member holds it", "members hold it")] if held else []


def _role_uses(key: str) -> list[str]:
    """The events that name a slot role (seats, who may take it, when it opens, sign-ups, the
    waitlist) and its sign-ups. Empty means it can be removed."""
    from apps.events.models import EligibilityRule, Opening, RoleCapacity, SignUp, Waitlist

    events = set(EligibilityRule.objects.filter(role=key).values_list("event", flat=True))
    events |= set(Opening.objects.filter(role=key).values_list("event", flat=True))
    for model in (RoleCapacity, SignUp, Waitlist):
        events |= set(
            model.objects.filter(role=key).values_list("slot__position__location__event", flat=True)
        )
    signups = SignUp.objects.filter(role=key).count()
    uses = [_count(len(events), "event", "events")] if events else []
    if signups:
        uses.append(_count(signups, "sign-up", "sign-ups"))
    return uses


def _kind_uses(key: str) -> list[str]:
    """The slots of a kind, and the events they are in. Empty means it can be removed."""
    from apps.events.models import Slot

    slots = Slot.objects.filter(kind=key)
    events = set(slots.values_list("position__location__event", flat=True))
    return (
        [_count(len(events), "event", "events"), _count(slots.count(), "slot", "slots")]
        if events
        else []
    )


ESTABLISHED = {
    "agreement": "a signed agreement and an approval",
    "assertion": "a sysadmin's say-so",
    "fcc_uls": "the FCC license lookup",
}
EXPIRY = [
    ("one_year", "A year from approval"),
    (
        "next_september_1_skip_august",
        "Until the next 1 September; approved in August, the one after",
    ),
]


def _credential_uses(key: str) -> list[str]:
    """What holds a credential's key: agreements that give it, signatures made for it, and the
    rules that ask for it (the club's default, a location's, an event's, a kind of slot's)."""
    from apps.credentials.models import AgreementDraft, AgreementTemplate, SignedAgreement
    from apps.events.models import EligibilityRule, Location

    agreements = (
        AgreementTemplate.objects.filter(credential__key=key, is_current=True).count()
        + AgreementDraft.objects.filter(credential__key=key).count()
    )
    signatures = SignedAgreement.objects.filter(credential__key=key).count()

    def asks(rule) -> bool:
        rows = rule.get("require_all_of", rule) if isinstance(rule, dict) else rule or []
        return any(isinstance(r, dict) and r.get("credential") == key for r in rows)

    rules = int(asks(setting("viability_rule_default.require_all_of", [])))
    rules += sum(
        asks(r)
        for r in Location.objects.exclude(viability_rule=None).values_list(
            "viability_rule", flat=True
        )
    )
    rules += sum(
        key in (c or [])
        for c in EligibilityRule.objects.values_list("required_credentials", flat=True)
    )
    rules += sum(
        key in (k.get("viability") or []) for k in setting("non_operating_slot_kinds", []) or []
    )
    uses = []
    if agreements:
        uses.append(_count(agreements, "agreement", "agreements"))
    if signatures:
        uses.append(_count(signatures, "signature", "signatures"))
    if rules:
        uses.append(_count(rules, "rule asks for it", "rules ask for it"))
    return uses


def _credential_words(item) -> list[str]:
    how = item.get("established_by", "agreement")
    words = [f"by {ESTABLISHED.get(how, how)}"]
    if how == "agreement":
        expiry = dict(EXPIRY).get(item.get("default_expiry", "one_year"), "")
        words.append(expiry[:1].lower() + expiry[1:])  # mid-sentence; the months keep capitals
    return words


# One entry per list. `setting` is the club setting holding it; `key_length` is the shortest
# column any model stores the key in; `at_least_one` keeps the last item from being removed;
# `flags` are tick boxes an item carries beside its name: (field, label, help, word on the list);
# `pick` is a list it carries, chosen from (field, label, help, choices); `choose` are one-of
# choices it carries (field, label, help, choices, default), and `set_once` one chosen only when
# it is added; `reserved` are keys the code itself uses, never made for an item, and `kept` keys
# the code relies on, so never removed; `words` say what an item is on its list and page;
# `after_save` runs with the new list.
LISTS: dict[str, dict[str, Any]] = {
    "categories": {
        "setting": "member_categories",
        "title": "Member categories",
        "noun": "category",
        "lede": "The kinds of member the club has. Each member is in one; agreements and events "
        "can be limited to some.",
        "uses": _category_uses,
        "key_length": 30,
        "at_least_one": True,
    },
    "positions": {
        "setting": "club_positions",
        "title": "Club positions",
        "noun": "position",
        "lede": "Officer posts and other roles, for the directory. A member may hold any number "
        "of them, and any number of members may hold the same one.",
        "uses": _position_uses,
        "key_length": 40,
        "at_least_one": False,
    },
    "roles": {
        "setting": "slot_roles",
        "title": "Slot roles",
        "noun": "role",
        "lede": "What somebody can be signed up as in a slot.",
        "uses": _role_uses,
        "key_length": 20,
        "at_least_one": True,
        "flags": [
            (
                "on_air",
                "Operates the station",
                "Counts as somebody on the air when a slot's coverage is worked out.",
                "on the air",
            ),
            (
                "requires_license",
                "Needs an amateur license",
                "Signing up as it needs a valid license of any class, unless an event sets its "
                "own rule. The first role ticked is the one mentors are asked for.",
                "needs a license",
            ),
        ],
    },
    "kinds": {
        "setting": "non_operating_slot_kinds",
        "title": "Other kinds of slot",
        "noun": "kind",
        "lede": "Setup, breakdown, training and anything else that is not operating time. An "
        "event's slots are operating unless given one of these.",
        "uses": _kind_uses,
        "key_length": 20,
        "at_least_one": False,
        "reserved": {"operating"},
        "pick": (
            "viability",
            "What a slot of this kind needs",
            "Somebody in the slot holds each of these before it counts as covered. None ticked: "
            "it is covered by anybody.",
            credential_choices,
        ),
    },
    "credentials": {
        "setting": "credential_types",
        "title": "Credentials",
        "noun": "credential",
        "lede": "What a member can hold: a license, station access, computer access, and any "
        "others. Agreements give them, and slots and events can ask for them.",
        "uses": _credential_uses,
        "key_length": 40,
        "at_least_one": True,
        "kept": {"amateur_license", "station_access", "it_access"},
        "words": _credential_words,
        "set_once": (
            "established_by",
            "How a member comes to hold it",
            "Chosen once, when it is added.",
            [
                ("agreement", "A signed agreement, then approval"),
                ("assertion", "A sysadmin says so"),
            ],
            "agreement",
        ),
        "choose": [
            (
                "default_expiry",
                "How long an approval lasts",
                "For a credential given by an agreement; an approver can set another date.",
                EXPIRY,
                "one_year",
            ),
        ],
        "after_save": lambda items: _sync_credentials(items),
        # The expiry is an approval's: shown for a credential given by an agreement only.
        "choose_if": lambda item: item.get("established_by", "agreement") == "agreement",
    },
}


def _sync_credentials(items) -> None:
    from apps.credentials.services import sync_credential_types

    sync_credential_types(items)


PAGE_OF = {spec["setting"]: name for name, spec in LISTS.items()}


class ItemForm(NoColon, forms.Form):
    label = forms.CharField(label="Name", max_length=80)

    def __init__(self, *args, others=(), flags=(), pick=None, choose=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.others = {o.casefold() for o in others}
        for field, label, help_text, _ in flags:
            self.fields[field] = forms.BooleanField(
                required=False, label=label, help_text=help_text
            )
        if pick:
            field, label, help_text, choices = pick
            self.fields[field] = forms.MultipleChoiceField(
                required=False,
                label=label,
                help_text=help_text,
                choices=choices(),
                widget=forms.CheckboxSelectMultiple,
            )
        for field, label, help_text, choices, default in choose:
            self.fields[field] = forms.ChoiceField(
                label=label, help_text=help_text, choices=choices, initial=default
            )

    def clean_label(self):
        label = self.cleaned_data["label"]
        if label.casefold() in self.others:
            raise forms.ValidationError(f"There is already one called {label}.")
        return label


def _spec(request, name: str) -> dict:
    if not request.user.may("edit_club_settings"):
        raise Http404
    try:
        return LISTS[name]
    except KeyError:
        raise Http404 from None


def _items(spec) -> list[dict]:
    return [dict(i) for i in setting(spec["setting"], []) or [] if isinstance(i, dict)]


def _new_key(label: str, spec, taken: set[str]) -> str:
    """A key from the first name, made once: lower case, underscores, unique."""
    base = slugify(label).replace("-", "_")[: spec["key_length"] - 3] or spec["noun"]
    key, n = base, 2
    taken = taken | spec.get("reserved", set())
    while key in taken:
        key, n = f"{base}_{n}", n + 1
    return key


def _picked(spec, item) -> list[str]:
    """What an item's chosen list reads as on the list page: "needs station access"."""
    if "pick" not in spec:
        return []
    field, _, _, choices = spec["pick"]
    names = dict(choices())
    held = [names.get(k, k).lower() for k in item.get(field) or []]
    return [f"needs {' and '.join(held)}" if held else "covered by anybody"]


@login_required
def list_page(request, name):
    spec = _spec(request, name)
    rows = [
        {
            **i,
            "sub": [word for f, _, _, word in spec.get("flags", []) if i.get(f)]
            + _picked(spec, i)
            + spec.get("words", lambda i: [])(i)
            + (spec["uses"](i["key"]) or ["not in use"]),
        }
        for i in _items(spec)
    ]
    return render(request, "ops/list.html", {"spec": spec, "name": name, "rows": rows})


@login_required
@require_http_methods(["GET", "POST"])
def item_page(request, name, key=None):
    spec = _spec(request, name)
    items = _items(spec)
    item = next((i for i in items if i.get("key") == key), None)
    if key is not None and item is None:
        raise Http404
    others = [i.get("label", "") for i in items if i is not item]
    uses = spec["uses"](key) if item else []
    refusal = None  # why an item not in use still cannot be removed
    if key in spec.get("kept", ()):
        refusal = "the application itself relies on it"
    elif len(items) == 1 and spec["at_least_one"]:
        refusal = f"the club needs at least one {spec['noun']}"
    if request.method == "POST" and request.POST.get("action") == "remove" and item:
        if uses:
            messages.error(request, f"Not removed: it is in use ({', '.join(uses)}).")
        elif refusal:
            messages.error(request, f"Not removed: {refusal}.")
        else:
            set_setting(request.user, spec["setting"], [i for i in items if i is not item])
            messages.success(request, f"{item['label']} removed.")
            return redirect("club_list", name)
        return redirect("club_list_item", name, key)
    flags, pick = spec.get("flags", []), spec.get("pick")
    choose = list(spec.get("choose", []))
    if item and not spec.get("choose_if", lambda i: True)(item):
        choose = []
    if item is None and spec.get("set_once"):
        choose.insert(0, spec["set_once"])
    # What an item carries beside its name, as it stands: a tick is off when absent.
    held = {f: bool(item.get(f)) for f, *_ in flags} if item else {}
    if item and pick:
        held[pick[0]] = list(item.get(pick[0]) or [])
    if item:
        held.update({f: item.get(f, default) for f, *_, default in choose})
    initial = {"label": item["label"], **held} if item else None
    form = ItemForm(
        request.POST or None, others=others, flags=flags, pick=pick, choose=choose, initial=initial
    )
    if request.method == "POST" and form.is_valid():
        label = form.cleaned_data["label"]
        fields = [f for f, *_ in flags] + ([pick[0]] if pick else []) + [f for f, *_ in choose]
        ticks = {f: form.cleaned_data[f] for f in fields}
        if item is None:
            taken = {i.get("key") for i in items}
            items.append({"key": _new_key(label, spec, taken), "label": label, **ticks})
            set_setting(request.user, spec["setting"], items)
            spec.get("after_save", lambda items: None)(items)
            messages.success(request, f"{label} added.")
        elif label != item["label"] or ticks != held:
            renamed = label != item["label"]
            item.update(label=label, **ticks)  # the key stays: members and records hold it
            set_setting(request.user, spec["setting"], items)
            spec.get("after_save", lambda items: None)(items)
            messages.success(
                request, f"Renamed to {label}." if renamed and not ticks else f"{label} saved."
            )
        else:
            messages.success(request, "Nothing changed.")
        return redirect("club_list", name)
    return render(
        request,
        "ops/list_item.html",
        {
            "spec": spec,
            "name": name,
            "item": item,
            "form": form,
            "uses": uses,
            "refusal": refusal,
            "words": spec.get("words", lambda i: [])(item) if item else [],
        },
    )
