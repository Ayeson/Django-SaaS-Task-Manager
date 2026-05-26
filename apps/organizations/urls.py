from django.urls import path
from . import views
app_name = "organizations"
urlpatterns = [
    path("onboard/", views.onboard, name="onboard"),
    path("switch/<slug:slug>/", views.switch, name="switch"),
]
