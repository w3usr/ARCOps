"""URL configuration. The API (TR-8) is mounted at /api/v1/; everything else is server-rendered."""

from django.contrib import admin
from django.urls import include, path, re_path
from django.views.generic import RedirectView, TemplateView

from apps.accounts import impersonate, views_entry, views_members, views_mfa
from apps.accounts.views import verify_address
from apps.credentials.views_reports import member_roster
from apps.ops import views_settings
from apps.ops.api import api
from apps.ops.views import branding_file, healthz, manifest, service_worker, too_many_requests

# A51: the help topics, each templates/help/<slug>.html at /help/<slug>/.
HELP_TOPICS = (
    *("account", "license", "station", "slots", "guardians", "mail"),  # Using ARCOps
    *("creating", "publishing", "on-the-day"),  # Running an event
    *("bringing-in", "mail-to-members", "approving", "levels"),  # Running the club
)

urlpatterns = [
    path("healthz", healthz, name="healthz"),
    path("too-many-requests/", too_many_requests, name="too_many_requests"),
    path("manifest.webmanifest", manifest, name="manifest"),
    # The admin signs in through allauth, so its second-factor rules apply there too.
    path(
        "admin/login/", RedirectView.as_view(url="/accounts/login/?next=/admin/", permanent=False)
    ),
    path("admin/", admin.site.urls),
    # Invitation only (FR-1): the public signup route shows a closed page.
    path(
        "accounts/signup/",
        TemplateView.as_view(template_name="account/signup_closed.html"),
        name="account_signup",
    ),
    # The second step at sign-in is the library's view with two facts added, so the page can
    # lead with the method the account holds (apps.accounts.views_mfa). It has to come first:
    # the last pattern with a name never wins.
    path("accounts/2fa/authenticate/", views_mfa.second_step, name="mfa_authenticate"),
    # Confirm Access offers the passkey on the page that asks, rather than behind a link to a
    # second page of the same name (apps.accounts.views_mfa).
    path("accounts/reauthenticate/", views_mfa.confirm_access, name="account_reauthenticate"),
    # Addresses belong to apps.accounts.addresses, which mirrors them into the library's table;
    # the library's own pages wrote that table directly, skipping the refusals and the log
    # there, so they send people to the profile, where the addresses are. The names stay, so
    # anything the library reverses still resolves.
    path("accounts/email/", RedirectView.as_view(url="/me/edit/"), name="account_email"),
    path(
        "accounts/confirm-email/",
        RedirectView.as_view(url="/me/edit/"),
        name="account_email_verification_sent",
    ),
    re_path(
        r"^accounts/confirm-email/(?P<key>[-:\w]+)/$",
        RedirectView.as_view(url="/me/edit/"),
        name="account_confirm_email",
    ),
    path("accounts/", include("allauth.urls")),
    path("api/v1/", api.urls),
    path("events/", include("apps.events.urls")),
    path("credentials/", include("apps.credentials.urls")),
    path("me/", include("apps.accounts.urls")),
    path("members/", views_members.members, name="members"),
    path("members/<int:pk>/", views_members.member_detail, name="member_detail"),
    path("members/<int:pk>/edit/", views_members.member_edit, name="member_edit"),
    path("members/<int:pk>/view-as/", impersonate.start, name="impersonate_start"),
    path("members/archive/", views_members.archive, name="archive"),
    path("members/hours/", views_members.hours, name="hours"),
    path("members/roster/", member_roster, name="member_roster"),
    # Entry links (FR-119, FR-120, FR-123): public pages, gated by the link's own state.
    path("join/<str:token>/", views_entry.join, name="join"),
    path("join/<str:token>/form/", views_entry.join_form, name="join_form"),
    path("join/<str:token>/names/", views_entry.join_names, name="join_names"),
    path("mentors/<str:token>/", views_entry.mentor_needs_page, name="mentor_needs"),
    path("join/return/<str:token>/", views_entry.return_through, name="return_through"),
    path("verify/<str:token>/", views_entry.verify_email, name="verify_email"),
    path("privacy/", views_settings.privacy, name="privacy"),
    # A47: the funding acknowledgment the footer links to, on every installation.
    path(
        "acknowledgments/",
        TemplateView.as_view(template_name="ops/acknowledgments.html"),
        name="acknowledgments",
    ),
    # A51: the help, open signed in or not, so someone holding an invitation can read it.
    path("help/", TemplateView.as_view(template_name="help/index.html"), name="help"),
    *(
        path(f"help/{t}/", TemplateView.as_view(template_name=f"help/{t}.html"), name=f"help_{t}")
        for t in HELP_TOPICS
    ),
    path("verify-address/<str:token>/", verify_address, name="verify_address"),
    path("sw.js", service_worker, name="service_worker"),
    path("branding/<str:name>", branding_file, name="branding_file"),
    path("", include("apps.ops.urls")),
]
