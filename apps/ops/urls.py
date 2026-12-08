from django.urls import path

from apps.comms import views as comms_views
from apps.comms import views_announce
from apps.credentials import views_agreements

from . import views, views_groups, views_lists, views_settings

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("ops/status/", views.status, name="job_status"),
    path("ops/components/", views.components, name="components"),
    path("ops/settings/", views_settings.settings_page, name="settings_page"),
    path("ops/groups/", views_groups.groups_page, name="groups_page"),
    path("ops/outbox/", comms_views.outbox, name="outbox"),
    path("announce/", views_announce.announce_view, name="announce_all"),
    path("announcements/", views_announce.announcements, name="announcements"),
    path("unsubscribe/<str:token>/", views_announce.unsubscribe, name="unsubscribe"),
    path("ops/templates/", comms_views.message_templates, name="message_templates"),
    path(
        "ops/templates/<str:key>/", comms_views.message_template_edit, name="message_template_edit"
    ),
    path("ops/lists/<slug:name>/", views_lists.list_page, name="club_list"),
    path("ops/lists/<slug:name>/new/", views_lists.item_page, name="club_list_new"),
    path("ops/lists/<slug:name>/<str:key>/", views_lists.item_page, name="club_list_item"),
    path("ops/agreements/", views_agreements.agreements_manage, name="agreements_manage"),
    path("ops/agreements/new/", views_agreements.agreement_edit, name="agreement_new"),
    path("ops/agreements/<str:key>/", views_agreements.agreement_edit, name="agreement_edit"),
]
