"""My messages (FR-82, FR-108), the officer outbox (FR-105), and template editing (FR-78)."""

from datetime import timedelta

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from tinymce.widgets import TinyMCE

from apps.ops.audit import record
from apps.ops.tables import chosen, summary
from apps.ops.templatetags.richtext import sanitise

from .defaults import DEFAULTS_BY_KEY, TEMPLATE_WORDS
from .models import MessageTemplate, Outbox
from .services import render_message, seed_templates


@login_required
def my_messages(request):
    qs = Outbox.objects.filter(user=request.user)
    page = Paginator(qs, 50).get_page(request.GET.get("page"))
    unread_ids = {m.pk for m in page.object_list if m.read_at is None}
    for m in page.object_list:
        m.was_unread = m.pk in unread_ids
    # A sysadmin viewing as the member reads nothing on their behalf: the view is read-only, and
    # the impersonation guard stops only POSTs.
    if unread_ids and not getattr(request, "impersonator", None):
        Outbox.objects.filter(pk__in=unread_ids).update(read_at=timezone.now())
    return render(request, "comms/my_messages.html", {"page": page})


@login_required
def outbox(request):
    if not request.user.may("view_outbox"):
        raise Http404
    picked = chosen(request, "state")["state"]
    qs = Outbox.objects.select_related("user")
    if picked:
        qs = qs.filter(state__in=picked)
    since = timezone.now() - timezone.timedelta(days=30)
    recent = Outbox.objects.filter(created__gte=since)
    counts = {
        "total": recent.count(),
        "sent": recent.filter(state=Outbox.State.SENT).count(),
        "failed": recent.filter(state=Outbox.State.FAILED).count(),
        "not_sent": recent.filter(state=Outbox.State.NOT_SENT).count(),
        "skipped": recent.filter(state=Outbox.State.SKIPPED).count(),
        "queued": recent.filter(
            state=Outbox.State.QUEUED
        ).count(),  # outbox:send's, within a minute
    }
    pager = request.GET.copy()
    pager.pop("page", None)
    return render(
        request,
        "ops/outbox.html",
        {
            "page": Paginator(qs, 100).get_page(request.GET.get("page")),
            "picked": picked,
            "states": Outbox.State.choices,
            "state_summary": summary(Outbox.State.choices, picked, "state"),
            "pager": pager.urlencode(),
            "counts": counts,
        },
    )


class TemplateForm(forms.ModelForm):
    class Meta:
        model = MessageTemplate
        fields = ["subject", "body_html"]
        widgets = {"body_html": TinyMCE(attrs={"rows": 14})}  # FR-115
        labels = {"body_html": "Body (HTML)"}

    def clean_body_html(self):
        return sanitise(self.cleaned_data["body_html"])


SAMPLE_CONTEXT = {
    "link": "https://example.org/me/invite/abc123/",
    "reset_link": "https://example.org/accounts/password/reset/",
    "expires": timezone.now() + timedelta(days=14),
    "days": 7,
    "via": "an example course link",
    "reason": "example reason",
    "person": {
        "full_name": "Sample Person",
        "short_name": "Sample N0CALL (T)",
        "callsign": "N0CALL",
    },
    "user": {"display_first": "Sample", "full_name": "Sample Person"},
    # A day's reminder (functional addendum A49) previews with two slots, as it is sent.
    "count": 2,
    "slots": [
        {
            "when_utc": f"{h}:00–{h + 1}:00 UTC",
            "role": "Operator",
            "location": "Club station",
            "position": "Run",
            "cannot_link": "https://example.org/events/cannot/abc123/",
        }
        for h in (14, 15)
    ],
}


@login_required
def message_templates(request):
    if not request.user.may("edit_club_settings"):
        raise Http404
    seed_templates()  # a fresh installation sees the shipped set at once
    rows = []
    for t in MessageTemplate.objects.order_by("key"):
        title, audience = TEMPLATE_WORDS.get(
            t.key, (t.key.replace(".", ": ").replace("_", " "), "")
        )
        rows.append({"template": t, "title": title, "audience": audience})
    rows.sort(key=lambda r: r["title"])
    return render(request, "ops/templates.html", {"rows": rows})


@login_required
def message_template_edit(request, key):
    if not request.user.may("edit_club_settings"):
        raise Http404
    seed_templates()
    tpl = get_object_or_404(MessageTemplate, key=key)
    if request.method == "POST":
        if request.POST.get("reset") and key in DEFAULTS_BY_KEY:
            d = DEFAULTS_BY_KEY[key]
            before = {"subject": tpl.subject, "body_html": tpl.body_html}
            tpl.subject, tpl.body_html, tpl.edited = d["subject"], d["body_html"], False
            tpl.save()
            record(request.user, "template.reset", tpl, before=before)
            messages.success(request, "Shipped default restored.")
            return redirect("message_template_edit", key=key)
        form = TemplateForm(request.POST, instance=tpl)
        if form.is_valid():
            before = {"subject": tpl.subject, "body_html": tpl.body_html}
            tpl = form.save(commit=False)
            tpl.edited = True
            tpl.save()
            record(
                request.user,
                "template.edited",
                tpl,
                before=before,
                after={"subject": tpl.subject, "body_html": tpl.body_html},
            )
            messages.success(request, "Template saved.")
            return redirect("message_template_edit", key=key)
    else:
        form = TemplateForm(instance=tpl)
    try:
        preview_subject, preview_body = render_message(key, SAMPLE_CONTEXT)
    except Exception as exc:  # noqa: BLE001 - a broken template must still be editable
        preview_subject, preview_body = "(template error)", f"<p>{exc}</p>"
    return render(
        request,
        "ops/template_edit.html",
        {
            "template": tpl,
            "title": TEMPLATE_WORDS.get(key, (key, ""))[0],
            "audience": TEMPLATE_WORDS.get(key, (key, ""))[1],
            "form": form,
            "preview_subject": preview_subject,
            "preview_body": preview_body,
        },
    )
