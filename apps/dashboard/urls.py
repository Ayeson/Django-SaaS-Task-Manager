from django.urls import path
from . import views
app_name = "dashboard"
urlpatterns = [
    path("", views.overview, name="overview"),
    path("analytics/", views.analytics, name="analytics"),
    path("analytics/export/", views.export_analytics, name="export_analytics"),
    path("calendar/", views.calendar, name="calendar"),
    path("team/", views.team, name="team"),
    path("settings/", views.settings_page, name="settings"),
]
