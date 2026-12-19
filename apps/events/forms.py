"""The forms of the event pages: details, start and end, locations, positions, captains, slots."""

from __future__ import annotations

from datetime import timedelta

from django import forms
from tinymce.widgets import TinyMCE

from apps.accounts.models import User
from apps.credentials.services import credential_choices, ladder
from apps.ops.config import setting
from apps.ops.forms import NoColon, utc_field
from apps.ops.templatetags.richtext import sanitise

from .models import Event, Position, Slot
from .services import meets
from .services.reshape import misfit
from .services.viability import club_rule

DEFAULT_EVENT_TYPES = [
    ("contest", "Contest"),
    ("activation", "Special-event or activation"),
    ("net", "Net"),
    ("training", "Training or workshop"),
    ("meeting", "Meeting"),
    ("other", "Other"),
]


def event_type_choices():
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
        if n is None or n == self._reminder_default:
            return None
        if n == 0:  # stored, it reads as "no value" and the reminder goes at the club's lead
            raise forms.ValidationError("A reminder goes at least 1 hour before the slot.")
        return n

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
        self.fields["type"] = forms.ChoiceField(choices=event_type_choices())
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

    cleaned_data: dict  # the form's it is mixed into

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
        choices = credential_choices()
        self._club_needs = {k for k in rule_keys(club_rule()) if k in dict(choices)}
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


def rule_keys(rule) -> list[str]:
    rows = rule.get("require_all_of", []) if isinstance(rule, dict) else rule or []
    return [r["credential"] for r in rows]
