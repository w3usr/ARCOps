"""Messages: templates, the outbox (FR-105), announcements (FR-75)."""

from django.conf import settings
from django.db import models


class MessageTemplate(models.Model):
    key = models.CharField(max_length=60, unique=True)
    subject = models.CharField(max_length=200)
    body_html = models.TextField()
    variables = models.JSONField(default=list, blank=True)  # documented beside the template (FR-78)
    edited = models.BooleanField(
        default=False
    )  # an interface edit survives club_import unless --reset
    updated = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.key


class Outbox(models.Model):
    """Every message the system composes, whether or not email delivery is on (FR-82, FR-105)."""

    class State(models.TextChoices):
        QUEUED = "queued", "Queued"  # waiting for the outbox:send job
        NOT_SENT = "not_sent", "Not sent (email off)"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"
        SKIPPED = "skipped", "Not emailed (preference off)"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="messages"
    )
    to_addresses = models.JSONField(default=list)
    reply_to = models.JSONField(default=list, blank=True)  # FR-69: announcements reply to people
    announcement = models.ForeignKey(
        "Announcement", null=True, blank=True, on_delete=models.SET_NULL, related_name="messages"
    )
    category = models.CharField(
        max_length=40
    )  # reminder | warning | announcement | account | agreement ...
    subject = models.CharField(max_length=200)
    # FR-112: the page a browser notification opens, when the message is about one
    link = models.CharField(max_length=500, blank=True)
    body_html = models.TextField()
    body_text = models.TextField(blank=True)
    state = models.CharField(max_length=10, choices=State.choices, default=State.NOT_SENT)
    error = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created"]
        verbose_name_plural = "outbox"


class Announcement(models.Model):
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+"
    )
    event = models.ForeignKey(
        "events.Event",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="announcements",
    )
    audience = models.JSONField(default=dict)  # the filters as chosen (FR-75)
    recipients = models.JSONField(
        default=list, blank=True
    )  # resolved: [[user id, short name], ...]
    recipient_count = models.PositiveIntegerField(default=0)
    subject = models.CharField(max_length=200)
    body_html = models.TextField()
    sent_outside = models.BooleanField(default=False)  # FR-106
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self) -> str:
        return f"{self.subject} ({self.recipient_count})"
