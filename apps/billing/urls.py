from django.urls import path
from . import views
app_name = "billing"
urlpatterns = [
    path("pricing/", views.pricing, name="pricing"),
    path("portal/", views.billing_portal, name="portal"),
    path("checkout/<str:plan_key>/", views.create_checkout, name="checkout"),
    path("webhook/", views.stripe_webhook, name="webhook"),
]
