from django.db import models
from apps.organizations.models import Organization

class Subscription(models.Model):
    organization = models.OneToOneField(Organization, on_delete=models.CASCADE, related_name="subscription")
    stripe_subscription_id = models.CharField(max_length=120, blank=True)
    plan = models.CharField(max_length=40, default="free")
    status = models.CharField(max_length=40, default="inactive")
    current_period_end = models.DateTimeField(null=True, blank=True)
    cancel_at_period_end = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

class Invoice(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="invoices")
    stripe_invoice_id = models.CharField(max_length=120)
    amount_due = models.PositiveIntegerField()
    currency = models.CharField(max_length=8, default="usd")
    hosted_url = models.URLField(blank=True)
    pdf_url = models.URLField(blank=True)
    status = models.CharField(max_length=40, default="open")
    created_at = models.DateTimeField(auto_now_add=True)
