import stripe
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest, JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from .models import Subscription, Invoice

stripe.api_key = settings.STRIPE_SECRET_KEY

PLANS = [
    {"key": "free", "name": "Free", "price": "$0", "features": ["1 project", "3 members", "Basic support"]},
    {"key": "pro_monthly", "name": "Pro", "price": "$19/mo", "features": ["Unlimited projects", "20 members", "Priority support"]},
    {"key": "enterprise_monthly", "name": "Enterprise", "price": "$99/mo", "features": ["Unlimited everything", "SSO", "Dedicated support"]},
]

def pricing(request):
    return render(request, "billing/pricing.html", {"plans": PLANS, "pk": settings.STRIPE_PUBLIC_KEY})

@login_required
def billing_portal(request):
    org = request.organization
    if not org: return redirect("organizations:onboard")
    sub, _ = Subscription.objects.get_or_create(organization=org)
    invoices = Invoice.objects.filter(organization=org)[:20]
    return render(request, "billing/portal.html", {"sub": sub, "invoices": invoices, "plans": PLANS})

@login_required
def create_checkout(request, plan_key):
    org = request.organization
    if not org: return redirect("organizations:onboard")
    price_id = settings.STRIPE_PRICES.get(plan_key)
    if not price_id: return HttpResponseBadRequest("Unknown plan")
    if not org.stripe_customer_id:
        customer = stripe.Customer.create(email=request.user.email, name=org.name)
        org.stripe_customer_id = customer.id; org.save(update_fields=["stripe_customer_id"])
    session = stripe.checkout.Session.create(
        customer=org.stripe_customer_id,
        mode="subscription",
        line_items=[{"price": price_id, "quantity": 1}],
        success_url=request.build_absolute_uri(reverse("billing:portal")) + "?ok=1",
        cancel_url=request.build_absolute_uri(reverse("billing:pricing")),
    )
    return redirect(session.url, permanent=False)

@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig = request.META.get("HTTP_STRIPE_SIGNATURE", "")
    try:
        event = stripe.Webhook.construct_event(payload, sig, settings.STRIPE_WEBHOOK_SECRET)
    except Exception as e:
        return HttpResponseBadRequest(str(e))
    t = event["type"]
    data = event["data"]["object"]
    if t in ("customer.subscription.created","customer.subscription.updated","customer.subscription.deleted"):
        from apps.organizations.models import Organization
        org = Organization.objects.filter(stripe_customer_id=data.get("customer")).first()
        if org:
            sub, _ = Subscription.objects.get_or_create(organization=org)
            sub.stripe_subscription_id = data.get("id","")
            sub.status = data.get("status","inactive")
            sub.cancel_at_period_end = data.get("cancel_at_period_end", False)
            sub.save()
    elif t == "invoice.paid":
        from apps.organizations.models import Organization
        org = Organization.objects.filter(stripe_customer_id=data.get("customer")).first()
        if org:
            Invoice.objects.update_or_create(
                stripe_invoice_id=data.get("id"),
                defaults=dict(organization=org, amount_due=data.get("amount_due",0),
                              currency=data.get("currency","usd"), hosted_url=data.get("hosted_invoice_url",""),
                              pdf_url=data.get("invoice_pdf",""), status=data.get("status","paid")),
            )
    return JsonResponse({"received": True})
