"""The club's own lists, each on a page of its own (requirements addendum A56).

The settings page had them as JSON in a text box: one missing comma refused the save, and the
keys the rest of the application stores were there to be renamed by accident. Here an item has
a name, which can change, and a key made from its first name, which cannot and is never shown.
An item still in use cannot be removed; the page says where it is used.
"""

from __future__ import annotations

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils.text import slugify
from django.views.decorators.http import require_http_methods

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


# One entry per list. `setting` is the club setting holding it; `key_length` is the shortest
# column any model stores the key in; `at_least_one` keeps the last item from being removed.
LISTS = {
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
}
PAGE_OF = {spec["setting"]: name for name, spec in LISTS.items()}


class ItemForm(NoColon, forms.Form):
    label = forms.CharField(label="Name", max_length=80)

    def __init__(self, *args, others=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.others = {o.casefold() for o in others}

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
    while key in taken:
        key, n = f"{base}_{n}", n + 1
    return key


@login_required
def list_page(request, name):
    spec = _spec(request, name)
    rows = [{**i, "uses": spec["uses"](i["key"])} for i in _items(spec)]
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
    if request.method == "POST" and request.POST.get("action") == "remove" and item:
        if uses:
            messages.error(request, f"Not removed: it is in use ({', '.join(uses)}).")
        elif len(items) == 1 and spec["at_least_one"]:
            messages.error(request, f"Not removed: the club needs at least one {spec['noun']}.")
        else:
            set_setting(request.user, spec["setting"], [i for i in items if i is not item])
            messages.success(request, f"{item['label']} removed.")
            return redirect("club_list", name)
        return redirect("club_list_item", name, key)
    form = ItemForm(
        request.POST or None, others=others, initial={"label": item["label"]} if item else None
    )
    if request.method == "POST" and form.is_valid():
        label = form.cleaned_data["label"]
        if item is None:
            taken = {i.get("key") for i in items}
            items.append({"key": _new_key(label, spec, taken), "label": label})
            set_setting(request.user, spec["setting"], items)
            messages.success(request, f"{label} added.")
        elif label != item["label"]:
            item["label"] = label  # the key stays: members and records hold it
            set_setting(request.user, spec["setting"], items)
            messages.success(request, f"Renamed to {label}.")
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
            "last": len(items) == 1 and spec["at_least_one"],
        },
    )
