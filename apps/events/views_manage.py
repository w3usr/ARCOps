"""
Creating and running an event without the Django admin (§2.2, FR-42, FR-44, FR-46 to FR-52).

Officers create events. An event's captains (every officer is one by definition; a member
becomes one by appointment) edit it from a single manage page: the details, the start and end,
the locations and positions, the captains, and the slot grid, which is generated inside the
on-air hours and can be regenerated freely until someone has signed up.
"""

from __future__ import annotations

import re
from datetime import timedelta

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, Prefetch, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.template.defaultfilters import pluralize
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html
from django.views.decorators.http import require_http_methods, require_POST
from tinymce.widgets import TinyMCE

from apps.accounts.models import User
from apps.accounts.pick import matches
from apps.credentials.services import ladder
from apps.ops import when
from apps.ops.audit import record
from apps.ops.config import setting
from apps.ops.forms import NoColon, utc_field
from apps.ops.templatetags.richtext import sanitise

from .contest_fields import CONTEST_FIELDS
from .form_pages import done, form_page, step_url
from .models import (
    Captaincy,
    Event,
    Location,
    Position,
    RoleCapacity,
    SignUp,
    Slot,
)
from .services import meets
from .services.manage import duplicate_event, generate_with_capacities, has_signups
from .services.reshape import misfit
from .services.slots import NOTHING_TO_ADD, left_outside, limit_report
from .services.viability import club_rule
from .views_rules import captained_event, rules_context
from .views_slots import _typed_utc, roster_or_slot

DEFAULT_EVENT_TYPES = [
    ("contest", "Contest"),
    ("activation", "Special-event or activation"),
    ("net", "Net"),
    ("training", "Training or workshop"),
    ("meeting", "Meeting"),
    ("other", "Other"),
]


def _types():
    cfg = setting("event_types", None)
    if cfg:
        return [(t["key"], t["label"]) for t in cfg]
    return DEFAULT_EVENT_TYPES


class EventForm(NoColon, forms.ModelForm):
    def clean_description_html(self):
        return sanitise(self.cleaned_data.get("description_html") or "")

    def clean_reminder_hours_before(self):
        """A value equal to the club's is the club's: not stored, so the event follows it."""
        n = self.cleaned_data.get("reminder_hours_before")
        return None if n is None or n == self._reminder_default else n

    def clean_checkin_opens_minutes_before(self):
        """As the reminder: the club's value is not stored, so the event follows it."""
        n = self.cleaned_data.get("checkin_opens_minutes_before")
        return None if n is None or n == self._checkin_default else n

    def clean_display_only(self):
        """Display only does not change under an event's slots, nor once it is out of draft: on,
        members would lose sight of their slots; off, a published event would take a roster with its
        steps undone (A17)."""
        on, event = self.cleaned_data.get("display_only"), self.instance
        if not event.pk or on == event.display_only:
            return on
        if on and Slot.objects.filter(position__location__event=event, cancelled=False).exists():
            raise forms.ValidationError(
                "An event with slots cannot become display only: members would lose sight of "
                "their slots. Make a new display-only event instead."
            )
        if not on and event.state != Event.State.DRAFT:
            raise forms.ValidationError(
                "A published display-only event cannot take a roster: take it back to draft "
                "first, then set up its start and end, locations and slots."
            )
        return on

    MEETS = ["repeats", "repeat_weekday", "repeat_week", "repeat_day", "meets_at", "meets_until"]

    def clean(self):
        """A display-only event says when it meets in fields: the pattern and
        a time, and what that pattern needs; any other event keeps none of them."""
        d = super().clean()
        if not d.get("display_only"):
            for f in self.MEETS:
                d[f] = None if f != "repeats" else ""
            return d
        needs = {
            "repeats": "Choose how often it meets.",
            "meets_at": "Give the time it starts.",
            "repeat_weekday": "Choose the day of the week."
            if d.get("repeats") in (meets.WEEKLY, meets.MONTHLY_WEEKDAY)
            else None,
            "repeat_week": "Choose which week of the month."
            if d.get("repeats") == meets.MONTHLY_WEEKDAY
            else None,
            "repeat_day": "Give the day of the month, 1 to 31."
            if d.get("repeats") == meets.MONTHLY_DATE
            else None,
        }
        for field, said in needs.items():
            if said and d.get(field) in (None, ""):
                self.add_error(field, said)
        start, end = d.get("meets_at"), d.get("meets_until")
        if start and end and end <= start:
            self.add_error("meets_until", "It has to end after it starts.")
        return d

    class Meta:
        model = Event
        fields = [
            "title",
            "type",
            "description_html",
            "rules_url",
            "min_license_class",
            "display_timezone",
            "reminder_hours_before",
            "checkin_opens_minutes_before",
            "display_only",
            "repeats",
            "repeat_weekday",
            "repeat_week",
            "repeat_day",
            "meets_at",
            "meets_until",
            "meeting_note",
        ]
        labels = {
            "description_html": "Description",
            "rules_url": "Rules link",
            "min_license_class": "Preferred license class",
            "reminder_hours_before": "Reminder, hours before each slot",
            "checkin_opens_minutes_before": "Check-in opens, minutes before each slot",
            "display_only": "Display only: on the calendar, no roster (a net, a meeting)",
            "meets_at": "Starts, local time",
            "meets_until": "Ends, local time (optional)",
            "meeting_note": "Note (optional)",
        }
        help_texts = {
            "meets_at": "In the event's local time zone, above.",
            "meeting_note": 'Anything the times do not say: "not during finals week", "on 146.52 '
            'MHz".',
        }
        widgets = {
            "description_html": TinyMCE(attrs={"rows": 8}),  # FR-115
            "meets_at": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),  # machine
            "meets_until": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),  # machine
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["type"] = forms.ChoiceField(choices=_types())
        self.fields["min_license_class"] = forms.ChoiceField(  # replaced, so Meta.labels is lost
            label="Preferred license class",
            choices=[("", "Any")] + [(c, c) for c in ladder()],
            required=False,
        )
        import zoneinfo

        self.fields["display_timezone"] = forms.ChoiceField(  # a drop-down, never free text
            label="The event's time zone",
            choices=[("", f"The club's ({setting('club.timezone', 'UTC')})")]
            + [(z, z) for z in sorted(zoneinfo.available_timezones())],
            required=False,
            help_text="For an event operated from somewhere else: mail and a regular meeting's time are given in it, and an hour limit by local day counts its days.",
        )
        self.fields[
            "description_html"
        ].help_text = "Plain text or simple HTML; shown at the top of the event."
        # The reminder shows the club's default filled in and tagged, not an empty box standing
        # for it. Left as it is, the event follows the club's value.
        self._reminder_default = int(setting("defaults.reminder_hours_before", 24))
        f = self.fields["reminder_hours_before"]
        f.default_tag, f.default_value = "Club default", self._reminder_default
        f.widget.attrs["data-default"] = str(self._reminder_default)
        f.help_text = "The club's default is set in Settings; a number here is this event's own."
        if self.instance.reminder_hours_before is None:
            self.initial["reminder_hours_before"] = self._reminder_default
        self._checkin_default = int(setting("defaults.checkin_opens_minutes_before", 30))
        f = self.fields["checkin_opens_minutes_before"]
        f.default_tag, f.default_value = "Club default", self._checkin_default
        f.widget.attrs["data-default"] = str(self._checkin_default)
        f.help_text = "The club's default is set in Settings; a number here is this event's own."
        if self.instance.checkin_opens_minutes_before is None:
            self.initial["checkin_opens_minutes_before"] = self._checkin_default
        # When it meets: asked only of a display-only event, and each part
        # only where the pattern needs it (the page reveals them; clean() checks the same).
        self.fields["repeats"] = forms.ChoiceField(
            label="How often it meets", choices=[("", "Choose…"), *meets.PATTERNS], required=False
        )
        self.fields["repeat_weekday"] = forms.TypedChoiceField(
            label="Day of the week",
            choices=[("", "Choose…"), *enumerate(meets.DAYS)],
            coerce=int,
            empty_value=None,
            required=False,
        )
        self.fields["repeat_week"] = forms.TypedChoiceField(
            label="Which week of the month",
            choices=[("", "Choose…"), *meets.WEEKS],
            coerce=int,
            empty_value=None,
            required=False,
        )
        self.fields["repeat_day"] = forms.IntegerField(
            label="Day of the month", min_value=1, max_value=31, required=False
        )
        only = "#id_display_only"
        for name in self.MEETS + ["meeting_note"]:
            self.fields[name].reveal = (only, "")
        self.fields["repeat_weekday"].reveal = (
            "#id_repeats",
            f"{meets.WEEKLY} {meets.MONTHLY_WEEKDAY}",
        )
        self.fields["repeat_week"].reveal = ("#id_repeats", meets.MONTHLY_WEEKDAY)
        self.fields["repeat_day"].reveal = ("#id_repeats", meets.MONTHLY_DATE)


class KbygForm(NoColon, forms.ModelForm):
    """Know before you go, a step of its own: written last, once the location's
    arrangements are known, and what participants read before they come."""

    def clean_kbyg_html(self):
        return sanitise(self.cleaned_data.get("kbyg_html") or "")

    class Meta:
        model = Event
        fields = ["kbyg_html"]
        labels = {"kbyg_html": "Know before you go"}
        help_texts = {
            "kbyg_html": "Shown under the roster and in each reminder: where to go, what to bring, "
            "who to call. A heading with nothing under it is left out."
        }
        widgets = {"kbyg_html": TinyMCE(attrs={"rows": 16})}


class SpanForm(NoColon, forms.Form):
    """A start and an end in UTC: the event's own (A32), or a range of on-air hours."""

    start = utc_field("Starts")
    end = utc_field("Ends", help_text="")

    def clean(self):
        d = super().clean()
        if d.get("start") and d.get("end") and d["end"] <= d["start"]:
            self.add_error("end", "The end must come after the start.")
        return d


def _num(size):
    """A whole number, sized to what it holds and without a spinner: a text box with the numeric
    keypad (GOV.UK Design System, Text input: not type=number). The form still checks it."""
    return forms.TextInput(
        attrs={"inputmode": "numeric", "pattern": "[0-9]*", "class": "num", "size": size}
    )


class FieldGroups:
    """Fields drawn in groups, each a fieldset with a legend, or loose where the legend is empty
    (forms/_fields.html; NN/g: visually group related labels and fields). `GROUPS` names them:
    a list of names is one row, and a list of lists is rows of their own whose columns line up
    (the generator's setup over its breakdown, each a count beside a length)."""

    GROUPS: list[tuple[str, list]] = []

    @property
    def field_groups(self):
        """(legend, rows, paired) for each group with a field left in it."""
        seats = [n for n in self.fields if n.startswith("cap_")]
        out = []
        for legend, names in self.GROUPS:
            paired = bool(names) and isinstance(names[0], list)
            rows = names if paired else [seats if names == ["cap_*"] else names]
            rows = [[self[n] for n in row if n in self.fields] for row in rows]
            rows = [row for row in rows if row]
            if rows:
                out.append((legend, rows, paired))
        return out


class SeatFields:
    """Seats per role (FR-49), starting from each role's configured default. In a group whose
    legend says what they are, each is named by its role alone."""

    def add_seat_fields(self, roles, label="{}"):
        for r in roles:
            self.fields[f"cap_{r['key']}"] = forms.IntegerField(
                label=label.format(r["label"]),
                min_value=0,
                max_value=20,
                initial=int(r.get("default_capacity", 1)),
                widget=_num(2),
            )

    def clean(self):
        d = super().clean()
        seats = [v for k, v in d.items() if k.startswith("cap_")]
        asked = [k for k in self.fields if k.startswith("cap_")]
        # Every role at 0 makes slots nobody can sign up for. Only said once
        # each count is a number, so it never stands beside "Enter a whole number".
        if asked and len(seats) == len(asked) and not any(seats):
            raise forms.ValidationError(
                "Give at least one seat: a slot with none cannot be signed up for."
            )
        return d

    def capacities(self) -> dict[str, int]:
        return {k[4:]: v for k, v in self.cleaned_data.items() if k.startswith("cap_")}


class GenerateForm(NoColon, FieldGroups, SeatFields, forms.Form):
    GROUPS = [
        ("Slots", ["minutes"]),
        (
            "Setup and breakdown",
            [["setup_slots", "setup_minutes"], ["breakdown_slots", "breakdown_minutes"]],
        ),
        ("Seats in each slot", ["cap_*"]),
    ]
    minutes = forms.IntegerField(
        label="Slot length (minutes)", min_value=15, max_value=720, initial=60, widget=_num(3)
    )
    setup_slots = forms.IntegerField(
        label="Setup slots before", min_value=0, max_value=6, initial=1, widget=_num(1)
    )
    breakdown_slots = forms.IntegerField(
        label="Breakdown slots after", min_value=0, max_value=6, initial=1, widget=_num(1)
    )
    # FR-47: "of chosen length and count". They show the slot length and follow it until typed
    # in: app.js copies it while untouched and marks *_edited once a
    # captain types; without script, a value still equal to the length shown follows the slot.
    setup_minutes = forms.IntegerField(
        label="Each setup slot (minutes)",
        min_value=15,
        max_value=720,
        required=False,
        widget=_num(3),
    )
    breakdown_minutes = forms.IntegerField(
        label="Each breakdown slot (minutes)",
        min_value=15,
        max_value=720,
        required=False,
        widget=_num(3),
    )
    setup_minutes_edited = forms.CharField(required=False, widget=forms.HiddenInput)
    breakdown_minutes_edited = forms.CharField(required=False, widget=forms.HiddenInput)

    def __init__(self, *args, roles, fill_only=False, **kwargs):
        super().__init__(*args, **kwargs)
        self._slot_default = int(setting("defaults.slot_length_minutes", 60))
        self.fields["minutes"].initial = self._slot_default  # FR-89
        for name in ("setup_minutes", "breakdown_minutes"):
            f = self.fields[name]
            f.initial = self._slot_default
            f.default_tag, f.default_value = "Same as a slot", self._slot_default
            f.default_tag_under = True  # under the box, so the count's label beside stays level
            f.widget.attrs.update(
                {"data-follows": "minutes", "data-default": str(self._slot_default)}
            )
        self.add_seat_fields(roles)
        if fill_only:  # filling makes operating slots only, so these would do nothing
            for name in (
                "setup_slots",
                "breakdown_slots",
                "setup_minutes",
                "breakdown_minutes",
                "setup_minutes_edited",
                "breakdown_minutes_edited",
            ):
                del self.fields[name]

    def clean(self):
        """A setup or breakdown length nobody typed in follows the slot length: the one
        shown, unedited, while the slot length changed, is the slot's."""
        data = super().clean()
        for name in ("setup_minutes", "breakdown_minutes"):
            if name in self.fields and not data.get(f"{name}_edited"):
                if data.get(name) in (None, self._slot_default):
                    data[name] = None  # None is an operating slot's length (slots.plan_slots)
        return data


class LocationForm(NoColon, FieldGroups, forms.Form):
    # One under another: two tick boxes beside two text boxes read as a jumble.
    GROUPS = [("", ["name", "address", "position", "is_club_station", "is_private_residence"])]

    name = forms.CharField(label="Name", max_length=120)
    address = forms.CharField(label="Address (optional)", max_length=200, required=False)
    position = forms.CharField(
        label="First position", max_length=60, required=False, help_text="Run, Mult, VHF…"
    )
    is_club_station = forms.BooleanField(
        label="This is the club station", required=False, initial=True
    )
    is_private_residence = forms.BooleanField(  # FR-51, section 4.2
        label="This is a private residence: show its address only to people signed up there",
        required=False,
    )

    def __init__(self, *args, editing=False, **kwargs):
        super().__init__(*args, **kwargs)
        if not editing:
            return
        del self.fields["position"]  # positions are added and renamed on their own
        # FR-51: a location's own directions, know-before-you-go text and viability rule. Asked
        # once the location exists, on a page: the editor's menus need one (docs/INTERFACE.md).
        from apps.credentials.models import CredentialType

        self.fields["directions_html"] = forms.CharField(
            label="Directions",
            required=False,
            widget=TinyMCE(attrs={"rows": 8}),
            help_text="How to get there and get in. Shown on the event page and in each "
            "reminder, to the people who are shown the address.",
        )
        self.fields["kbyg_html"] = forms.CharField(
            label="Know before you go, at this location",
            required=False,
            widget=TinyMCE(attrs={"rows": 8}),
            help_text="Shown with the directions, and ahead of the event's own in each reminder.",
        )
        # What a slot here needs starts from the club's rule, ticked as it is, and saved as it
        # is the location keeps following the club's. It replaces
        # a box for "its own rule": a change to the ticks is its own rule.
        choices = [(t.key, t.label) for t in CredentialType.objects.order_by("label")]
        self._club_needs = {k for k in _rule_keys(club_rule()) if k in dict(choices)}
        self.fields["needs"] = forms.MultipleChoiceField(
            label="A slot here needs someone with",
            required=False,
            widget=forms.CheckboxSelectMultiple,
            choices=choices,
            help_text="Ticked as the club's rule until you change it; none ticked, a slot here "
            "needs nothing.",
        )
        self.fields["needs"].default_tag = "Club default"
        self.fields["needs"].showing_default = (
            set(self.initial.get("needs") or []) == self._club_needs
        )

    def clean_directions_html(self):
        return sanitise(self.cleaned_data.get("directions_html") or "")

    def clean_kbyg_html(self):
        return sanitise(self.cleaned_data.get("kbyg_html") or "")

    def rule(self):
        """The location's viability rule as it is stored: None while it is the club's (FR-61),
        so a later change to the club's rule reaches it."""
        if set(self.cleaned_data.get("needs", [])) == self._club_needs:
            return None
        return {
            "require_all_of": [
                # the license is asked for as the club's default asks: at the event's class
                {
                    "credential": k,
                    **({"min_class_from_event": True} if k == "amateur_license" else {}),
                }
                for k in self.cleaned_data.get("needs", [])
            ]
        }


class PositionForm(NoColon, forms.Form):
    name = forms.CharField(
        label="Position name", max_length=60, required=False, help_text="Run, Mult, VHF…"
    )


class CaptainForm(NoColon, forms.Form):
    user = forms.ModelChoiceField(
        queryset=User.objects.none(),
        label="Member",
        error_messages={"required": "Type part of a name or callsign, then choose who."},
    )

    def __init__(self, *args, event, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["user"].queryset = User.objects.with_access().exclude(captaincies__event=event)


class AddSlotForm(NoColon, FieldGroups, SeatFields, forms.Form):
    """One slot by hand, beside a grid that may already have people in it (FR-46, FR-47)."""

    GROUPS = [("", ["position", "start", "minutes", "kind"]), ("Seats in this slot", ["cap_*"])]

    position = forms.ModelChoiceField(queryset=Position.objects.none(), empty_label=None)
    start = utc_field("Starts")
    minutes = forms.IntegerField(
        label="Length (minutes)", min_value=15, max_value=720, widget=_num(3)
    )
    kind = forms.ChoiceField(label="Kind")

    def __init__(self, *args, event, roles, **kwargs):
        # Its own ids: the on-air range and generator forms on the same page have a start, a length and
        # seats too, and a label must not point at another form's field.
        kwargs.setdefault("auto_id", "slot-%s")
        super().__init__(*args, **kwargs)
        self.event = event
        self.fields["position"].queryset = (
            Position.objects.filter(location__event=event)
            .select_related("location")
            .order_by("location__order", "order")
        )
        self.fields["minutes"].initial = int(setting("defaults.slot_length_minutes", 60))
        self.fields["kind"].choices = [("operating", "Operating")] + [
            (k["key"], k["label"]) for k in setting("non_operating_slot_kinds", []) or []
        ]
        self.add_seat_fields(roles)

    def clean(self):
        d = super().clean()
        start, minutes, position = d.get("start"), d.get("minutes"), d.get("position")
        if not (start and minutes and position):
            return d
        end = start + timedelta(minutes=minutes)
        d["start"], d["end"] = start, end
        why = misfit(Slot(position=position, kind=d.get("kind")), start, end)
        if why:
            self.add_error("start", why)
        return d


KBYG_OUTLINE = (
    "<h2>Where and when</h2><p></p>"
    "<h2>Getting into the station</h2><p></p>"
    "<h2>What to bring</h2><p></p>"
    "<h2>Operating and logging</h2><p></p>"
    "<h2>If something goes wrong</h2><p></p>"
    "<h2>Who to contact</h2><p></p>"
)


def kbyg_outline() -> str:
    """FR-77: the headings a new event's Know-before-you-go starts with. The club can replace
    the outline in its configuration (`defaults.kbyg_outline_html`)."""
    return setting("defaults.kbyg_outline_html", None) or KBYG_OUTLINE


@login_required
@require_http_methods(["GET", "POST"])
def event_create(request):
    """New event: the Details step of an event not made yet. Saving makes the draft and
    goes on to its start and end (A32)."""
    if not request.user.may("manage_events"):
        raise Http404
    form = EventForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        event = form.save(commit=False)
        event.created_by = request.user
        event.kbyg_html = kbyg_outline()  # FR-77: it starts with the outline
        event.save()
        if not event.display_only:  # FR-51: it starts at the club station
            station = Location.objects.create(
                event=event,
                name=setting("club.station_location_name") or "Club station",
                is_club_station=True,
                address=setting("club.station_address") or "",
                directions_html=setting("club.station_directions_html") or "",
                kbyg_html=setting("club.station_kbyg_html") or "",
            )
            Position.objects.create(location=station, name="Station")
        Captaincy.objects.get_or_create(event=event, user=request.user)
        record(request.user, "event.created", event, after={"title": event.title})
        messages.success(request, "Draft created.")
        return to_step(event.pk, "span")
    return render(
        request,
        "events/stages/new.html",
        {"event": None, "form": form, "steps": stages(None), "step": stages(None)[0]},
    )


@login_required
def event_manage(request, pk, step=None):
    """Manage, one step at a time. `/manage/` opens on the step to do next."""
    event = captained_event(request, pk)
    if step is None:
        return to_step(pk, _landing(event))
    if step in OLD_TABS:
        return redirect("event_step", pk=pk, step=OLD_TABS[step], permanent=True)
    if step not in STEP_NAMES:
        raise Http404
    if step == "kbyg":
        return _kbyg(request, event)
    if step == "slots":
        return _step_page(request, event, step, **_on_air_context(event))
    return _step_page(request, event, step)


def _kbyg(request, event):
    """The Know before you go step: a page with the editor, as Edit details is (its menus need
    the page, docs/INTERFACE.md), saved here and back to the step."""
    form = KbygForm(request.POST or None, instance=event)
    if request.method == "POST" and form.is_valid():
        form.save()
        record(request.user, "event.edited", event, after={"kbyg_html": "changed"})
        messages.success(request, "Saved.")
        return to_step(event.pk, "kbyg")
    return _step_page(request, event, "kbyg", form=form)


@login_required
@require_http_methods(["GET", "POST"])
def event_edit(request, pk):
    """The event's details: read on Setup, edited here. A page, not a dialog: the rich
    text editor puts its menus on the page body, where a modal dialog would hide them."""
    event = captained_event(request, pk)
    form = EventForm(request.POST or None, instance=event)
    if request.method == "POST" and form.is_valid():

        def plain(v):  # a meeting's time is not JSON; the audit row keeps it as text
            return v.isoformat() if hasattr(v, "isoformat") else v

        before = {f: plain(form.initial.get(f)) for f in form.changed_data}
        form.save()
        record(
            request.user,
            "event.edited",
            event,
            before=before,
            after={f: plain(getattr(event, f)) for f in form.changed_data},
        )
        messages.success(request, "Saved.")
        return to_step(pk, "details")
    return form_page(
        request,
        event,
        form,
        heading="Edit details",
        submit="Save details",
        step="details",
        fields="events/forms/_one_per_line.html",  # unrelated fields: one a line
        editor=True,
    )


def _details(event) -> list[tuple[str, str]]:
    """Setup's read of the event's details, label and value, in the form's order."""
    from apps.ops.templatetags.richtext import richtext

    rows = [
        ("Title", event.title),
        ("Type", dict(_types()).get(event.type, event.type)),
        (
            "Description",
            richtext(event.description_html) if event.description_html else "None yet",
        ),
        ("Rules link", event.rules_url or "None"),
        ("Preferred license class", event.min_license_class or "Any"),
        (
            "The event's time zone",
            event.display_timezone or f"The club's ({setting('club.timezone', 'UTC')})",
        ),
        (
            "Reminder, hours before each slot",
            event.reminder_hours_before
            or f"The club's default ({setting('defaults.reminder_hours_before', 24)})",
        ),
        (
            "Check-in opens, minutes before each slot",
            event.checkin_opens_minutes_before
            if event.checkin_opens_minutes_before is not None
            else f"The club's default ({setting('defaults.checkin_opens_minutes_before', 30)})",
        ),
    ]
    if event.display_only:
        said = " ".join(x for x in (meets.describe(event), event.meeting_note) if x)
        rows.append(("Display only", f"Yes: on the calendar, no roster. {said}".strip()))
    return rows


def _summary(event, steps, captains) -> list[dict]:
    """The Publish step's check of every step while the event is a draft (GOV.UK's Check
    answers): one row per step, what it holds, and a link to change it. A required step not done
    reads "Not done yet"; publishing stays allowed, as it was."""
    from apps.ops.templatetags.labels import role_label

    span = when.local_span(event.start, event.end, year=True) if event.start and event.end else ""
    places = "; ".join(
        f"{loc.name}: {', '.join(p.name for p in loc.positions.all())}"
        for loc in event.locations.prefetch_related("positions").order_by("order")
    )
    slots = Slot.objects.filter(position__location__event=event, cancelled=False).count()
    held = f"{slots} slot{pluralize(slots)}" if slots else ""
    lim = getattr(event, "limit", None)
    limits = [
        f"{lim.max_hours_per_day:g} h a day" if lim and lim.max_hours_per_day else "",
        f"{lim.max_total_hours:g} h in all" if lim and lim.max_total_hours else "",
        f"breaks of {lim.min_break_minutes} min" if lim and lim.min_break_minutes else "",
    ]
    if held and any(limits):
        held += "; limits: " + ", ".join(x for x in limits if x)
    rules = event.eligibility_rules.filter(slot__isnull=True)
    openings = event.openings.count()
    said = (
        [f"who may sign up set for {', '.join(role_label(r.role) for r in rules)}"] if rules else []
    )
    said += [f"{openings} opening{pluralize(openings)}"] if openings else []
    holds = {
        "details": f"{event.title}, {dict(_types()).get(event.type, event.type)}",
        "span": span,
        "locations": places,
        "slots": held,
        "rules": "; ".join(said).capitalize() if said else "Club defaults",
    }
    rows = []
    for st in steps:
        if st["key"] == "publish":
            continue
        value = holds.get(st["key"]) or st["word"]
        if st["key"] in ("details", "span", "locations", "slots") and not holds[st["key"]]:
            value = "None" if st.get("optional") else "Not done yet"
        rows.append(
            {
                "key": st["key"],
                "name": st["name"],
                "value": value,
                "missing": value == "Not done yet",
            }
        )
    names = ", ".join(c.user.full_name for c in captains) or "None"
    rows.append({"key": "publish", "name": "Captains", "value": names, "anchor": "cap"})
    return rows


# Manage as steps under one progress bar, in place of the tabs and the
# four-step guide beside them, which had drifted apart. One list, so the bar, the page you land on
# and each step's foot cannot disagree. Each step is a page of its own, drawn by the server, so it
# works with JavaScript off and can be linked to. docs/INTERFACE.md, "A page that edits many things".
STEP_NAMES = {
    "details": "Details",
    "span": "Event start and end",
    "locations": "Locations",
    "slots": "Slots",
    "publish": "Publish",
    "rules": "Sign-up rules",
    "contest": "Contest details",
    "kbyg": "Know before you go",
}
# The tabs' old addresses: bookmarks and pages left open still land.
OLD_TABS = {"setup": "details", "status": "publish", "periods": "span"}  # periods: until A32
LIVE = (Event.State.PUBLISHED, Event.State.LOCKED, Event.State.COMPLETED)


def stages(event, positions: bool = False, slot_count: int = 0) -> list[dict]:
    """Every step of setting `event` up, in order: the required ones numbered, then the optional.

    Each says whether it is done, whether it can be opened yet, and one word of state. A
    display-only event (a net, a meeting) has no roster, so no locations, slots or sign-up rules,
    and a start and end is optional for it. With no event, it is one being created:
    Details is the step you are on, and nothing else can be opened until it is saved."""
    if event is None:
        new = [
            {"key": k, "done": False, "open": k == "details", "after": "Details"}
            for k in STEP_NAMES
        ]
        new = [s for s in new if s["key"] not in ("rules", "contest", "kbyg")]
        for n, s in enumerate(new, 1):
            s.update(name=STEP_NAMES[s["key"]], number=n, next=s["key"] == "details")
            s["word"] = "Next" if s["open"] else "After Details"
        return new
    spanned = bool(event.start and event.end)
    shown_only = event.display_only
    steps = [
        {"key": "details", "done": True},
        {"key": "span", "done": spanned, "optional": shown_only},
    ]
    if not shown_only:
        steps += [
            {"key": "locations", "done": positions},
            {
                "key": "slots",
                "done": bool(slot_count),
                "open": spanned and positions,
                "after": "Locations" if not positions else "Event start and end",
            },
        ]
    steps.append({"key": "publish", "done": event.state in LIVE, "word": event.get_state_display()})
    nxt = next((s for s in steps if not s["done"] and not s.get("optional")), None)
    for n, s in enumerate(steps, 1):
        s.update(name=STEP_NAMES[s["key"]], number=n, next=s is nxt)
        s.setdefault("open", True)
        if "word" not in s:
            s["word"] = (
                "Done"
                if s["done"]
                else f"After {s['after']}"
                if not s["open"]
                else "Next"
                if s["next"]
                else "Optional"
                if s.get("optional")
                else "To do"
            )
    # An optional step's chip carries a check when it holds something of its own (`filled`; named
    # apart from `done`, which drives Next and Publish).
    extras = []
    if not shown_only:
        rules = (
            event.eligibility_rules.filter(slot__isnull=True).exists() or event.openings.exists()
        )
        extras.append(
            {"key": "rules", "word": "Set" if rules else "Club defaults", "filled": rules}
        )
        filled = bool(event.contest_fields or event.calendar_ref)
        if event.type == "contest" or filled:
            extras.append(
                {
                    "key": "contest",
                    "word": "Filled in" if filled else "Not filled in",
                    "filled": filled,
                }
            )
        from .services.notify import drop_empty_sections

        written = bool(re.sub(r"<[^>]+>|&nbsp;|\s", "", drop_empty_sections(event.kbyg_html or "")))
        extras.append(
            {"key": "kbyg", "word": "Written" if written else "Outline only", "filled": written}
        )
    for s in extras:
        s.update(name=STEP_NAMES[s["key"]], optional=True, extra=True, open=True)
    return steps + extras


def not_ready(event, steps) -> str:
    """Why a draft cannot be published yet, as the end of a sentence; "" when it can. Publishing
    waits for the required steps, so nobody sees an event with nothing to sign
    up for; and a roster event that has ended is not published, so nobody is told
    about one that is over. The Publish button is greyed with this line, and the
    server refuses the same."""
    names = [
        s["name"]
        for s in steps
        if not s.get("extra") and not s.get("optional") and not s["done"] and s["key"] != "publish"
    ]
    if names:
        listed = f"{', '.join(names[:-1])} and {names[-1]}" if len(names) > 1 else names[0]
        return f"{listed} {'are' if len(names) > 1 else 'is'} not done yet."
    end = event.end
    if not event.display_only and end and end <= timezone.now():
        return f"it ended on {when.local(end, year=True)}."
    return ""


def publish_blocker(event) -> str:
    """not_ready() for an event, working out its steps."""
    positions = Position.objects.filter(location__event=event).exists()
    slots = Slot.objects.filter(position__location__event=event, cancelled=False).count()
    return not_ready(event, stages(event, positions, slots))


def to_step(pk, step):
    """Back to the step a form was on."""
    return redirect("event_step", pk=pk, step=step)


def _landing(event) -> str:
    """`/manage/` opens on the first required step not done, else Publish."""
    positions = Position.objects.filter(location__event=event).exists()
    slots = Slot.objects.filter(position__location__event=event, cancelled=False).count()
    nxt = next((s for s in stages(event, positions, slots) if s.get("next")), None)
    return nxt["key"] if nxt else "publish"


def _step_page(request, event, step, **extra):
    """One step of Manage. Its forms are pages of their own, so it binds none."""
    positions = (
        Position.objects.filter(location__event=event)
        .select_related("location")
        .order_by("location__order", "order")
    )
    slot_count = Slot.objects.filter(position__location__event=event, cancelled=False).count()
    all_steps = stages(event, positions.exists(), slot_count)
    captains = event.captaincies.select_related("user").order_by("user__last_name")
    here = next((s for s in all_steps if s["key"] == step), None)
    if here is None or not here["open"]:
        raise Http404
    # The foot walks the numbered steps only; the optional ones are not a sequence.
    seq = [s for s in all_steps if not s.get("extra")]
    i = seq.index(here) if here in seq else None
    back = seq[i - 1] if i else None
    onward = seq[i + 1] if i is not None and i + 1 < len(seq) else None
    return render(
        request,
        f"events/stages/{step}.html",
        {
            "event": event,
            "step": here,
            "steps": [s for s in all_steps if not s.get("extra")],
            "extras": [s for s in all_steps if s.get("extra")],
            "back": back,
            "onward": onward if onward and onward["open"] else None,
            "details": _details(event),
            # each position with its slot count, for the Locations step's rows
            "locations": event.locations.prefetch_related(
                Prefetch(
                    "positions",
                    queryset=Position.objects.annotate(
                        live_slots=Count("slots", filter=Q(slots__cancelled=False), distinct=True),
                        people=Count("slots__signups__user", distinct=True),
                    ),
                )
            ).order_by("order"),
            "positions": positions,
            "captains": captains,
            # Appointing captains (§2.2) and cancelling the event are officers'.
            "may_manage_events": request.user.may("manage_events"),
            "deletable": deletable(event),
            # an event members can see keeps a position (position_delete)
            "keeps_a_position": event.state != Event.State.DRAFT and len(positions) == 1,
            "slot_count": slot_count,
            "signups_exist": has_signups(event),
            "limits": limit_report(event),
            "contest_fields": CONTEST_FIELDS,
            **rules_context(event),
            "missing": not_ready(event, all_steps) if event.state == Event.State.DRAFT else "",
            "summary": _summary(event, all_steps, captains)
            if step == "publish" and event.state == Event.State.DRAFT
            else None,
            **extra,
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def span_edit(request, pk):
    """The event's start and end, set or put right (FR-38 as A32: one per event,
    edited, never removed). Made longer, every slot stays and Add slots to the empty hours fills
    the new time. Made shorter, the operating slots left outside it are canceled; while anybody is
    signed up in one, nothing changes."""
    from .services.slots import chosen, set_on_air

    event = captained_event(request, pk)

    typed = when.typed  # 2026-11-21T21:00, as the box takes it (A35)
    form = SpanForm(
        request.POST or None, initial={"start": typed(event.start), "end": typed(event.end)}
    )
    if request.method == "POST" and form.is_valid():
        start, end = form.cleaned_data["start"], form.cleaned_data["end"]
        slots = left_outside(event, start, end)
        people = SignUp.objects.filter(slot__in=slots).values("user").distinct().count()
        if people:
            form.add_error(
                None,
                f"{people} {'person is' if people == 1 else 'people are'} signed up in the "
                f"{len(slots)} slot{pluralize(len(slots))} this would leave outside the event. "
                "Remove them from their slots, or cancel those slots and tell them, first.",
            )
        else:
            was = (
                f"{event.start:%Y-%m-%d %H:%M}–{event.end:%Y-%m-%d %H:%M} UTC"
                if event.start and event.end
                else None
            )
            with (
                transaction.atomic()
            ):  # all of it or none: never on-air hours deleted and not rewritten
                event.start, event.end = start, end
                event.save(update_fields=["start", "end"])
                n = Slot.objects.filter(pk__in=[s.pk for s in slots]).update(cancelled=True)
                if event.on_air_ranges.exists():  # the on-air hours stay inside the start and end
                    set_on_air(event, chosen(event))
                record(
                    request.user,
                    "event.edited",
                    event,
                    before={"start and end": was},
                    after={
                        "start and end": f"{start:%Y-%m-%d %H:%M}–{end:%Y-%m-%d %H:%M} UTC",
                        "slots canceled": n,
                    },
                )
            gone = (
                f" The {n} slot{pluralize(n)} left outside it {'was' if n == 1 else 'were'} canceled."
                if n
                else ""
            )
            messages.success(request, f"Start and end saved.{gone}")
            if end <= timezone.now():  # most often a wrong year
                messages.warning(
                    request,
                    f"This event ended on {when.local(end, year=True)}, before now. Check the year.",
                )
            return done(request, step_url(pk, "span"))
    return form_page(
        request,
        event,
        form,
        heading="Event start and end",
        submit="Save start and end",
        step="span",
        intro="When the event begins and ends. A break in the middle, as a split contest "
        "has, goes in the on-air hours on Slots. Made longer, every slot stays, and Add slots to "
        "the empty hours fills the new time. Made shorter, the slots left outside it are canceled."
        if event.start
        else "When the event begins and ends. A break in the middle, as a split contest "
        "has, goes in the on-air hours on Slots.",
    )


@login_required
@require_http_methods(["GET", "POST"])
def location_add(request, pk):
    event = captained_event(request, pk)
    form = LocationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        loc = Location.objects.create(
            event=event,
            name=d["name"].strip(),
            is_club_station=d["is_club_station"],
            is_private_residence=d["is_private_residence"],
            address=d["address"].strip(),
            order=event.locations.count() + 1,
        )
        first = Position.objects.create(
            location=loc, name=d["position"].strip() or "Station", order=1
        )
        record(
            request.user,
            "event.edited",
            event,
            before={"location": None},
            after={"location": loc.name, "position": first.name},
        )
        messages.success(request, f"Location “{loc.name}” added with its first position.")
        return done(request, step_url(pk, "locations"))
    return form_page(
        request, event, form, heading="Add a location", submit="Add location", step="locations"
    )


def _rule_keys(rule) -> list[str]:
    rows = rule.get("require_all_of", []) if isinstance(rule, dict) else rule or []
    return [r["credential"] for r in rows]


@login_required
@require_http_methods(["GET", "POST"])
def location_edit(request, pk, location_id):
    """FR-51: everything about a location after it is added: its name, address and marks, its
    directions and know-before-you-go text, and its own viability rule. A page, not a dialog,
    as Edit details is: the rich text editor needs one."""
    event = captained_event(request, pk)
    loc = get_object_or_404(Location, pk=location_id, event=event)
    plain = ("name", "address", "is_club_station", "is_private_residence")
    text = ("directions_html", "kbyg_html")
    form = LocationForm(
        request.POST or None,
        editing=True,
        initial={
            **{f: getattr(loc, f) for f in plain + text},
            # its own rule, or the club's it follows: what applies, ticked
            "needs": _rule_keys(
                loc.viability_rule if loc.viability_rule is not None else club_rule()
            ),
        },
    )
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        before = {f: getattr(loc, f) for f in plain}
        was_text, was_rule = {f: getattr(loc, f) for f in text}, loc.viability_rule
        loc.name, loc.address = d["name"].strip(), d["address"].strip()
        loc.is_club_station = d["is_club_station"]
        loc.is_private_residence = d["is_private_residence"]
        loc.directions_html, loc.kbyg_html = d["directions_html"], d["kbyg_html"]
        loc.viability_rule = form.rule()
        loc.save()
        changed = {f: getattr(loc, f) for f in plain if before[f] != getattr(loc, f)}
        changed |= {f: "changed" for f in text if was_text[f] != getattr(loc, f)}
        if was_rule != loc.viability_rule:
            changed["needs"] = (
                _rule_keys(loc.viability_rule) if loc.viability_rule else "the club's rule"
            )
        if changed:
            record(
                request.user,
                "event.edited",
                event,
                before={
                    "location": before["name"],
                    **{f: before[f] for f in changed if f in before},
                },
                after={"location": loc.name, **changed},
            )
        messages.success(request, f"Location “{loc.name}” saved.")
        return done(request, step_url(pk, "locations"))
    return form_page(
        request,
        event,
        form,
        heading=f"Edit {loc.name}",
        submit="Save location",
        step="locations",
        fields="events/forms/_one_per_line.html",
        editor=True,
    )


@login_required
@require_http_methods(["GET", "POST"])
def position_add(request, pk, location_id):
    event = captained_event(request, pk)
    loc = get_object_or_404(Location, pk=location_id, event=event)
    form = PositionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        name = form.cleaned_data["name"].strip() or f"Position {loc.positions.count() + 1}"
        Position.objects.create(location=loc, name=name, order=loc.positions.count() + 1)
        record(
            request.user,
            "event.edited",
            event,
            before={"position": None, "location": loc.name},
            after={"position": name},
        )
        messages.success(request, f"Position “{name}” added.")
        return done(request, step_url(pk, "locations"))
    return form_page(
        request,
        event,
        form,
        heading=f"Add a position at {loc.name}",
        submit="Add position",
        step="locations",
    )


@login_required
@require_http_methods(["GET", "POST"])
def position_edit(request, pk, position_id):
    """A position renamed; its slots and sign-ups stay with it."""
    event = captained_event(request, pk)
    pos = get_object_or_404(Position, pk=position_id, location__event=event)
    form = PositionForm(request.POST or None, initial={"name": pos.name})
    form.fields["name"].required = True  # adding fills in a name; renaming to nothing would not
    if request.method == "POST" and form.is_valid():
        old, pos.name = pos.name, form.cleaned_data["name"].strip()
        if pos.name != old:
            pos.save(update_fields=["name"])
            record(
                request.user,
                "event.edited",
                event,
                before={"position": old, "location": pos.location.name},
                after={"position": pos.name},
            )
        messages.success(request, f"Position “{pos.name}” saved.")
        return done(request, step_url(pk, "locations"))
    return form_page(
        request, event, form, heading=f"Rename {pos.name}", submit="Save position", step="locations"
    )


@login_required
@require_POST
def position_delete(request, pk, position_id):
    """A position removed with its slots, behind a confirmation that says how many;
    never while anybody is signed up in one. The last position of a location takes
    the location with it, since a location is its positions; an event that members can see keeps
    at least one, or its roster would be a page with nothing on it."""
    event = captained_event(request, pk)
    pos = get_object_or_404(Position, pk=position_id, location__event=event)
    loc = pos.location
    people = SignUp.objects.filter(slot__position=pos).values("user").distinct().count()
    if people:
        messages.error(
            request,
            f"Nothing was removed: {people} {'person is' if people == 1 else 'people are'} signed "
            "up in its slots. Remove them from their slots, or cancel those slots and tell them, "
            "first.",
        )
        return to_step(pk, "locations")
    only = not Position.objects.filter(location__event=event).exclude(pk=pos.pk).exists()
    if only and event.state != Event.State.DRAFT:
        messages.error(
            request, "Nothing was removed. A published event keeps at least one position."
        )
        return to_step(pk, "locations")
    slots = pos.slots.filter(cancelled=False).count()
    last_here = loc.positions.count() == 1
    record(
        request.user,
        "event.edited",
        event,
        before={"position": pos.name, "location": loc.name, "slots": slots},
        after={"position": None, **({"location": None} if last_here else {})},
    )
    (loc if last_here else pos).delete()
    with_it = f" with its {slots} slot{pluralize(slots)}" if slots else ""
    also = f" “{loc.name}” had no other position and went with it." if last_here else ""
    messages.success(request, f"Position “{pos.name}” removed{with_it}.{also}")
    return to_step(pk, "locations")


@login_required
@require_http_methods(["GET", "POST"])
def captain_add(request, pk):
    # §2.2: captains are appointed by an officer or sysadmin, so a member who is captain of
    # this event runs it but does not choose who else does.
    if not request.user.may("manage_events"):
        raise Http404
    event = get_object_or_404(Event, pk=pk)
    # Find: with script off it posts, and the page comes back with the matches
    finding = bool(request.POST.get("find"))
    form = CaptainForm(None if finding else (request.POST or None), event=event)
    q = (request.POST if finding else request.GET).get("q", "").strip()
    found, more = matches(form.fields["user"].queryset, q)
    if request.method == "POST" and not finding and form.is_valid():
        user = form.cleaned_data["user"]
        Captaincy.objects.get_or_create(event=event, user=user)
        record(request.user, "captain.added", event, after={"user": user.pk})
        messages.success(request, f"{user.short_name} is now a captain of this event.")
        return done(request, step_url(pk, "publish"))
    return form_page(
        request,
        event,
        form,
        heading="Appoint a captain",
        submit="Appoint captain",
        step="publish",
        intro="Every officer already has a captain's powers on every event; appoint here to "
        "give them to a member for this event only.",
        fields="events/forms/_captain_pick.html",
        pick={"q": q, "found": found, "more": more},
    )


@login_required
@require_POST
def captain_remove(request, pk, user_id):
    if not request.user.may("manage_events"):  # §2.2, as in captain_add
        raise Http404
    event = get_object_or_404(Event, pk=pk)
    captaincy = get_object_or_404(Captaincy, event=event, user_id=user_id)
    # The captains are who the event's notices go to (notify.captains_of); an event left with
    # none would go quiet without anyone being told.
    if event.captaincies.count() == 1:
        messages.error(request, "An event keeps at least one captain; appoint another first.")
        return to_step(pk, "publish")
    captaincy.delete()
    record(request.user, "captain.removed", event, before={"user": user_id})
    messages.success(request, "Captain removed.")
    return to_step(pk, "publish")


def _preview(event, positions, form, fill) -> str:
    """The generator's line before anything is made, for the fields as they stand."""
    from .services.slots import chosen, describe

    if form.is_bound and not form.is_valid():
        return ""
    d = form.cleaned_data if form.is_bound else {name: f.initial for name, f in form.fields.items()}
    stretches = len(chosen(event))
    text = describe(
        event,
        positions,
        minutes=int(d.get("minutes") or 60),
        setup_slots=int(d.get("setup_slots") or 0),
        breakdown_slots=int(d.get("breakdown_slots") or 0),
        fill=fill,
    )
    if stretches and text != NOTHING_TO_ADD:  # the club's own hours, not the whole event
        text = f"{text.rstrip('.')}, in the on-air hours ({stretches} stretch{pluralize(stretches, 'es')})."
    return text


def _preview_parts(text: str) -> dict:
    """The line as a headline and the rest: "51 slots" over "51 per position × 1 position…"."""
    head, sep, rest = text.partition(": ")
    parts = {"preview_head": head, "preview_rest": rest} if sep else {"preview_head": text}
    return parts | {"preview_nothing": text == NOTHING_TO_ADD}


@login_required
@require_http_methods(["GET", "POST"])
def slots_generate(request, pk):
    """The generator (FR-46 to FR-48): a page of its own, opened in Manage's dialog. On an
    empty roster it builds the grid; once slots exist it adds to the empty hours, and,
    while nobody has signed up, can replace the grid behind its confirmation."""
    event = captained_event(request, pk)
    roles = setting("slot_roles", []) or []
    positions = list(Position.objects.filter(location__event=event))
    if not (event.start and event.end) or not positions:
        messages.error(request, "Set the event's start and end, and add a location, first.")
        return done(request, step_url(pk, "slots"))
    existing = Slot.objects.filter(position__location__event=event)
    slot_count = existing.filter(cancelled=False).count()
    signups = has_signups(event)
    form = GenerateForm(request.POST or None, roles=roles, fill_only=bool(slot_count and signups))

    def page():
        return form_page(
            request,
            event,
            form,
            # Named as the button that opened it: once slots exist, that is what it does.
            heading="Add slots to the empty hours" if slot_count else "Generate slots",
            submit="Generate slots",
            step="slots",
            fields="events/forms/generate.html",
            actions="events/forms/generate_actions.html",
            refused="Nothing was generated; correct the fields marked below.",
            intro=(
                "Fills only the time that has no slot yet, in every position, and keeps every "
                "slot, seat count and sign-up. It makes operating slots only: setup and breakdown "
                "slots are added one at a time."
                + ("" if signups else " Regenerate slots replaces the whole grid instead.")
                if slot_count
                else "One slot per position for each interval of the on-air hours, plus setup "
                "and breakdown slots at the ends."
            ),
            slot_count=slot_count,
            signups_exist=signups,
            **_preview_parts(_preview(event, positions, form, fill=bool(slot_count))),
        )

    if request.method != "POST":
        return page()
    # Adding to the empty hours keeps every slot, seat count and sign-up, so it needs neither a
    # confirmation nor an empty roster. Replacing needs both.
    fill = request.POST.get("mode") == "fill"
    if not fill and signups:
        messages.error(request, "Members have signed up; the grid cannot be rebuilt under them.")
        return done(request, step_url(pk, "slots"))
    if not form.is_valid():
        return page()
    if not fill and existing.exists() and request.POST.get("confirmed") != "yes":
        # Regenerating deletes every seat count, closed flag, and eligibility override on the
        # grid. It used to be the page's primary button, with nothing in between.
        partial = bool(request.headers.get("HX-Request"))
        return render(
            request,
            "events/confirm_regenerate.html",
            {
                "event": event,
                "slot_count": slot_count,  # on the roster; canceled ones go too, unseen
                "partial": partial,
                "base_template": "events/_dialog_base.html" if partial else "base.html",
                "fields": [
                    (k, v) for k, v in request.POST.items() if k not in ("csrfmiddlewaretoken",)
                ],
            },
        )
    # One transaction: a failure partway leaves the old grid, not half of a new one.
    with transaction.atomic():
        if not fill:
            existing.delete()
        created = generate_with_capacities(
            event,
            positions,
            form.cleaned_data["minutes"],
            form.cleaned_data.get("setup_slots", 0),
            form.cleaned_data.get("breakdown_slots", 0),
            form.capacities(),
            fill=fill,
            setup_minutes=form.cleaned_data.get("setup_minutes"),
            breakdown_minutes=form.cleaned_data.get("breakdown_minutes"),
        )
        record(
            request.user,
            "slots.generated",
            event,
            after={"count": len(created), "mode": "fill" if fill else "replace"},
        )
    if fill and not created:
        messages.info(request, "Every hour you asked for already has a slot; nothing added.")
        return done(request, step_url(pk, "slots"))
    if fill:
        messages.success(
            request,
            f"Added {len(created)} slot{pluralize(len(created))} to the empty hours across "
            f"{len(positions)} position{pluralize(len(positions))}. The {slot_count} already on "
            "the roster are unchanged.",
        )
    else:
        messages.success(
            request, f"{len(created)} slots generated across {len(positions)} position(s)."
        )
    return done(request, reverse("event_detail", args=[pk]))


def _on_air_context(event, **forms_) -> dict:
    """What the Slots step needs to show the on-air hours (ranges only): the
    stretches in words, the hours against the whole event, and the slots that fall outside them."""
    from .services.slots import chosen, clip, span_of

    stretches, span = chosen(event), span_of(event)

    def hours(spans):
        return sum((b - a).total_seconds() for a, b in spans) / 3600

    def label(a, b):
        return when.local_span(a, b, year=True)

    outside = 0
    if stretches:
        for slot in Slot.objects.filter(
            position__location__event=event, cancelled=False, kind="operating"
        ):
            if clip([(slot.start, slot.end)], stretches) != [(slot.start, slot.end)]:
                outside += 1
    return {
        "on_air_stretches": [{"i": i, "label": label(a, b)} for i, (a, b) in enumerate(stretches)],
        "on_air_hours": hours(stretches) if stretches else hours(span),
        "event_hours": hours(span),
        "slots_outside": outside,
        "range_form": forms_.get("range_form") or SpanForm(auto_id="onair-%s"),
    }


@login_required
@require_POST
def on_air_save(request, pk):
    """Save the on-air hours (A15, A16), each back to the Slots step in place: a range typed to the
    minute, added to the stretches; one stretch removed; or the whole event again. Slots are never
    touched."""
    from .services.slots import chosen, clip, set_on_air, span_of

    event = captained_event(request, pk)
    what = request.POST.get("what", "")
    base = chosen(event)  # [] means the whole event: a range added to that starts afresh

    def saved(spans, note=""):
        kept = set_on_air(event, spans)
        record(request.user, "event.on_air_set", event, after={"stretches": len(kept)})
        if kept:
            hours = sum((b - a).total_seconds() for a, b in kept) / 3600
            messages.success(
                request,
                f"On-air hours saved: {hours:g} hour{pluralize(hours)} in {len(kept)} "
                f"stretch{pluralize(len(kept), 'es')}.{note}",
            )
        else:
            messages.success(request, "On the air for the whole event." + note)
        return to_step(pk, "slots")

    if what == "whole":
        return saved([])
    if what == "remove":
        i = int(request.POST.get("i", -1)) if request.POST.get("i", "").isdigit() else -1
        if not 0 <= i < len(base):
            raise Http404
        rest = base[:i] + base[i + 1 :]
        if not rest:
            return saved([], " The last stretch is gone, so the whole event is on the air again.")
        return saved(rest)
    if what == "range":
        form = SpanForm(request.POST, auto_id="onair-%s")
        if form.is_valid():
            asked = (form.cleaned_data["start"], form.cleaned_data["end"])
            inside = clip([asked], span_of(event))
            if not inside:
                form.add_error("start", "That range falls outside the event's start and end.")
            else:
                note = (
                    "" if inside == [asked] else " The range was cut to the event's start and end."
                )
                return saved(base + inside, note)
        return _step_page(request, event, "slots", **_on_air_context(event, range_form=form))
    raise Http404


@login_required
@require_POST
def slots_preview(request, pk):
    """The generator's line, again, as its fields change (htmx)."""
    event = captained_event(request, pk)
    positions = list(Position.objects.filter(location__event=event))
    live = Slot.objects.filter(position__location__event=event, cancelled=False).exists()
    # The same form the page drew: without setup and breakdown once only filling is possible.
    form = GenerateForm(
        request.POST, roles=setting("slot_roles", []) or [], fill_only=live and has_signups(event)
    )
    return render(
        request,
        "events/forms/_preview.html",
        _preview_parts(_preview(event, positions, form, fill=live)),
    )


@login_required
@require_http_methods(["GET", "POST"])
def slot_add(request, pk):
    """One slot by hand, whether or not anyone has signed up: nothing else on the grid changes
    (FR-46). Its seats are set as it is made, which is when a captain knows them (FR-49)."""
    event = captained_event(request, pk)
    form = AddSlotForm(request.POST or None, event=event, roles=setting("slot_roles", []) or [])
    if request.method != "POST" or not form.is_valid():
        return form_page(
            request,
            event,
            form,
            heading="Add a slot",
            submit="Add the slot",
            step="slots",
            refused="No slot was added; correct the fields marked below.",
            intro="One slot, beside whatever is on the grid, people included. A slot added by "
            "mistake is canceled from its own page, which is also how one is re-timed.",
        )
    d = form.cleaned_data
    slot = Slot.objects.create(
        position=d["position"], start=d["start"], end=d["end"], kind=d["kind"]
    )
    seats = {role: n for role, n in form.capacities().items() if n > 0}
    RoleCapacity.objects.bulk_create(
        RoleCapacity(slot=slot, role=role, capacity=n) for role, n in seats.items()
    )
    record(
        request.user,
        "slot.added",
        slot,
        after={
            "position": str(d["position"]),
            "start": d["start"].isoformat(),
            "end": d["end"].isoformat(),
            "kind": d["kind"],
            "seats": seats,
        },
    )
    messages.success(
        request,
        format_html(
            'Slot added: <a href="{}">{} {}</a>.',
            reverse("slot_detail", args=[event.pk, slot.pk]),
            d["position"],
            when.local_span(d["start"], d["end"], year=True),
        ),
    )
    return done(request, step_url(pk, "slots"))


@login_required
@require_POST
def slot_toggle(request, slot_id):
    """FR-52: close (not bookable) or reopen a slot; cancel it outright."""
    slot = get_object_or_404(Slot, pk=slot_id)
    event = slot.event
    if not request.user.can_captain(event):
        raise Http404
    what = request.POST.get("what")
    if what == "close":
        slot.closed = not slot.closed
        slot.save(update_fields=["closed"])
        record(request.user, "slot.close" if slot.closed else "slot.reopen", slot)  # as slots.close
        messages.success(request, "Slot closed." if slot.closed else "Slot reopened.")
    elif what == "cancel":
        if slot.signups.exists():
            reason = request.POST.get("reason", "").strip()[:300]
            if slot.kept:  # attendance would be deleted with the sign-ups
                messages.error(request, slot.kept)
            elif request.POST.get("confirmed") == "yes" and not reason:
                messages.error(request, "Give a reason; the people in the slot are told it.")
            elif request.POST.get("confirmed") == "yes":
                from .services.notify import cancel_slot_with_people

                n = cancel_slot_with_people(request.user, slot, reason)
                messages.success(request, f"Slot canceled; {n} person(s) told.")
            else:
                messages.error(
                    request,
                    "This slot has people in it. Cancel it from the slot page with a reason, so they are told; or remove the sign-ups first.",
                )
        elif request.POST.get("confirmed") == "yes":  # the dialog's button
            slot.cancelled = True
            slot.save(update_fields=["cancelled"])
            record(request.user, "slot.cancelled", slot)
            messages.success(request, "Slot canceled.")
        else:
            messages.error(request, "Cancel the slot from its page; it asks you to confirm.")
    if slot.cancelled:  # gone from the roster, so there is no slot to come back to
        return redirect("event_detail", pk=event.pk)
    return roster_or_slot(request, slot)


@login_required
@require_POST
def event_duplicate(request, pk):
    """FR-42: a copy on new dates. The dialog asks when the copy starts, in UTC, and every date
    moves by the difference from this event's start; with no start given, the dates stay."""
    event = captained_event(request, pk)
    shift, typed, was = timedelta(0), request.POST.get("start", "").strip(), event.start
    if typed and was:
        start, unreadable = _typed_utc(typed, request.POST, event)
        if start is None:
            messages.error(
                request,
                f"Nothing was copied. {unreadable}"
                if unreadable
                else "Nothing was copied: the start was not a date and time.",
            )
            return to_step(pk, "publish")
        shift = start - was
    copy = duplicate_event(event, request.user, shift=shift)
    now = copy.start
    record(
        request.user,
        "event.duplicated",
        copy,
        before={"from": event.pk},
        after={"starts": now.isoformat() if now else None},
    )
    starting = f", starting {when.local(now, year=True)}" if now else ""
    messages.success(
        request,
        f"Copied as a draft{starting}. Its start and end, on-air hours, slots and openings moved "
        "with it.",
    )
    return to_step(copy.pk, "span")


@login_required
@require_POST
def event_cancel(request, pk):
    # Only an officer cancels an event; a member made captain runs it but cannot call it off.
    if not request.user.may("manage_events"):
        raise Http404
    event = get_object_or_404(Event, pk=pk)
    reason = request.POST.get("reason", "").strip()[:300]
    if request.POST.get("confirm") != "yes" or not reason:
        messages.error(request, "Give a reason and tick the confirmation to cancel the event.")
        return to_step(pk, "publish")
    from .services.notify import event_cancelled

    # Only an event still to run is canceled: a completed one keeps its record (A22), and a
    # canceled one is not canceled again. One conditional update, so two at once (a stale page,
    # a double click) cannot both send the notices.
    live = (Event.State.DRAFT, Event.State.PUBLISHED, Event.State.LOCKED)
    if not Event.objects.filter(pk=event.pk, state__in=live).update(state=Event.State.CANCELLED):
        messages.error(request, "Nothing changed: only an event still to run can be canceled.")
        return to_step(pk, "publish")
    event.state = Event.State.CANCELLED
    told = event_cancelled(request.user, event, reason)
    record(request.user, "event.cancelled", event, after={"reason": reason, "people_told": told})
    messages.success(
        request,
        f"Event canceled; {told} person(s) told. It stays in the record; members no longer see it as upcoming.",
    )
    return redirect("event_list")


def deletable(event) -> bool:
    """A draft nobody but its captains ever saw: never published, so no member has met it."""
    return event.state == Event.State.DRAFT and event.published_at is None


@login_required
@require_POST
def event_delete(request, pk):
    """A draft made by mistake, or a copy not wanted, is deleted outright: no
    member ever saw it, so there is nobody to tell and nothing for the record to keep but the
    audit log's line. Once an event has been published it is canceled, never deleted. An
    officer's, as canceling is."""
    if not request.user.may("manage_events"):
        raise Http404
    event = get_object_or_404(Event, pk=pk)
    if not deletable(event):
        messages.error(request, "Nothing was deleted: only a draft never published can be.")
        return to_step(pk, "publish")
    if request.POST.get("confirm") != "yes":
        messages.error(request, "Tick the confirmation to delete the draft.")
        return to_step(pk, "publish")
    record(request.user, "event.deleted", event, before={"title": event.title})
    title = event.title
    event.delete()
    messages.success(request, f"Draft “{title}” deleted.")
    return redirect("event_list")
