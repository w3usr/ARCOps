"""FR-90: a sysadmin adds and edits the club's agreements in the interface (FR-21, FR-30).

Publishing changed text makes a new version; signed records keep the version they signed
(A52). After a club is created this is the only way an agreement changes (technical addendum A36). Text can wait
as a draft, one per
agreement, which members never see (A53).
"""

from __future__ import annotations

import datetime as dt
import re
from typing import cast

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.text import slugify
from django.views.decorators.http import require_http_methods
from tinymce.widgets import TinyMCE

from apps.ops.audit import record
from apps.ops.config import setting
from apps.ops.forms import NoColon
from apps.ops.templatetags.richtext import sanitise

from .models import AgreementDraft, AgreementTemplate, CredentialType
from .services import club_credential_types, publish_agreement


class AgreementForm(NoColon, forms.Form):
    credential = forms.ModelChoiceField(
        queryset=CredentialType.objects.none(),  # set per form: the club's list can change
        to_field_name="key",
        label="What signing it gives",
        help_text="Approved, it grants this access.",
    )
    title = forms.CharField(max_length=160, label="Title")
    audience = forms.MultipleChoiceField(
        widget=forms.CheckboxSelectMultiple,
        label="Who signs it",
        help_text="Members of the categories ticked are asked to sign it.",
    )
    html = forms.CharField(
        widget=TinyMCE(attrs={"rows": 20}),
        label="Text",
        # An empty box fails the required check before clean_html runs: say it the same way.
        error_messages={"required": "The agreement needs its text."},
    )
    resign_by = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
        label="Re-sign by",
        help_text="Publishing changed text makes a new version. Give a date, and members who "
        "signed an earlier one sign this one by then; leave it empty, and their approvals "
        "stand until they expire.",
    )

    def __init__(
        self, *args, current: AgreementTemplate | None = None, key: str | None = None, **kwargs
    ):
        super().__init__(*args, **kwargs)
        self.current, self.key = current, key
        cast(forms.MultipleChoiceField, self.fields["audience"]).choices = [
            (c["key"], c.get("label", c["key"])) for c in setting("member_categories", []) or []
        ]
        if current:
            del self.fields["credential"]  # a version's credential is the agreement's
        else:
            cast(
                forms.ModelChoiceField, self.fields["credential"]
            ).queryset = club_credential_types().filter(established_by="agreement")
            del self.fields["resign_by"]  # a first version has nothing earlier to re-sign

    def clean_html(self):
        html = sanitise(self.cleaned_data["html"])
        if not html.strip():
            raise forms.ValidationError("The agreement needs its text.")
        return html

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        new_key = _key_for(title)
        if not self.key and (
            AgreementTemplate.objects.filter(key=new_key).exists()
            or AgreementDraft.objects.filter(key=new_key).exists()
        ):
            raise forms.ValidationError("There is already an agreement of this name.")
        return title

    def clean_resign_by(self):
        date = self.cleaned_data.get("resign_by")
        html = self.cleaned_data.get("html", "")
        # The current version's own date, shown and sent back with its text unchanged, is no
        # choice made now; with new text it would be the new version's, so it must hold then.
        unchanged = (
            self.current and date == self.current.resign_by and _same_text(html, self.current.html)
        )
        # A past date ends every earlier approval at the next nightly run.
        if date and not unchanged and date < timezone.now().date():
            raise forms.ValidationError("A date from today on is needed.")
        return date


def _same_text(a: str, b: str) -> bool:
    """The editor re-spaces HTML it was given: an untouched text must not read as a change."""

    def norm(html: str) -> str:
        return re.sub(r"\s+", " ", re.sub(r">\s+<", "><", html)).strip()

    return norm(a) == norm(b)


def _key_for(title: str) -> str:
    return slugify(title).replace("-", "_")[:60] or "agreement"


def _may_edit(request) -> None:
    if not request.user.may("edit_club_settings"):
        raise Http404


@login_required
def agreements_manage(request):
    _may_edit(request)
    drafts = {d.key: d for d in AgreementDraft.objects.select_related("credential")}
    rows = [
        {"t": t, "draft": drafts.pop(t.key, None)}
        for t in AgreementTemplate.objects.filter(is_current=True)
        .select_related("credential")
        .annotate(signed=Count("signatures"))
    ]
    rows += [{"t": None, "draft": d} for d in drafts.values()]  # not yet published
    for r in rows:
        r["key"], r["title"] = (r["t"] or r["draft"]).key, (r["t"] or r["draft"]).title
    rows.sort(key=lambda r: r["title"].lower())
    return render(request, "credentials/manage.html", {"rows": rows})


def _publish(request, form, current, draft, key):
    d = form.cleaned_data
    resign_by: dt.date | None = d.get("resign_by")
    if current and _same_text(d["html"], current.html):
        d["html"] = current.html
    template, is_new = publish_agreement(
        key=key,
        credential=current.credential if current else d["credential"],
        title=d["title"],
        audience=d["audience"],
        html=d["html"],
        source="interface",
        resign_by=resign_by,
        actor=request.user,
    )
    if not is_new and template.version > 1 and template.resign_by != resign_by:
        before = str(template.resign_by or "")
        template.resign_by = resign_by
        template.save(update_fields=["resign_by"])
        record(
            request.user, "agreement.resign_by", template, before=before, after=str(resign_by or "")
        )
    changed = is_new or (current.title, current.audience, current.resign_by) != (
        template.title,
        template.audience,
        template.resign_by,
    )
    if changed and template.source != "interface":
        template.source = "interface"  # edited here: the file no longer speaks for it
        template.save(update_fields=["source"])
    if draft:
        draft.delete()
    messages.success(
        request, f"Version {template.version} published." if is_new else "Agreement saved."
    )


def _save_draft(request, form, current, draft, key):
    d = form.cleaned_data
    draft = draft or AgreementDraft(key=key)
    draft.credential = current.credential if current else d["credential"]
    draft.title, draft.audience, draft.html = d["title"], d["audience"], d["html"]
    draft.resign_by, draft.updated_by = d.get("resign_by"), request.user
    draft.save()
    record(request.user, "agreement.draft_saved", draft, after={"key": key})
    messages.success(
        request,
        f"Draft saved. Members still see version {current.version}."
        if current
        else "Draft saved. Members see nothing of it until it is published.",
    )


@login_required
@require_http_methods(["GET", "POST"])
def agreement_edit(request, key: str | None = None):
    _may_edit(request)
    current = draft = None
    if key is not None:
        current = AgreementTemplate.objects.filter(key=key, is_current=True).first()
        draft = AgreementDraft.objects.filter(key=key).first()
        if current is None and draft is None:
            raise Http404
    if request.method == "POST":
        action = request.POST.get("action", "publish")
        if action == "discard":
            if draft:
                record(request.user, "agreement.draft_discarded", draft, before={"key": key})
                draft.delete()
                messages.success(request, "Draft discarded.")
            return redirect("agreement_edit", key=key) if current else redirect("agreements_manage")
        form = AgreementForm(request.POST, current=current, key=key)
        if form.is_valid():
            key = key or _key_for(form.cleaned_data["title"])
            if action == "draft":
                _save_draft(request, form, current, draft, key)
            else:
                _publish(request, form, current, draft, key)
            return redirect("agreement_edit", key=key)
        messages.error(
            request, "Nothing was saved. Correct the fields marked below; what you typed is kept."
        )
    else:
        source = draft or current
        form = AgreementForm(
            current=current,
            key=key,
            initial={
                "credential": source.credential.key,
                "title": source.title,
                "audience": source.audience,
                "html": source.html,
                "resign_by": source.resign_by,
            }
            if source
            else {"audience": [c["key"] for c in setting("member_categories", []) or []]},
        )
    versions = (
        AgreementTemplate.objects.filter(key=key)
        .annotate(signed=Count("signatures"))
        .order_by("-version")
        if current
        else []
    )
    return render(
        request,
        "credentials/manage_edit.html",
        {"form": form, "current": current, "draft": draft, "versions": versions},
    )
