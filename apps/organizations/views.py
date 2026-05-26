from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .forms import OrgForm
from .models import Organization, Membership

@login_required
def onboard(request):
    if request.method == "POST":
        form = OrgForm(request.POST)
        if form.is_valid():
            org = form.save(commit=False)
            org.owner = request.user
            org.save()
            Membership.objects.create(organization=org, user=request.user, role=Membership.Role.OWNER)
            request.session["org_id"] = org.id
            return redirect("dashboard:overview")
    else:
        form = OrgForm()
    return render(request, "organizations/onboard.html", {"form": form})

@login_required
def switch(request, slug):
    org = get_object_or_404(Organization, slug=slug, memberships__user=request.user)
    request.session["org_id"] = org.id
    return redirect("dashboard:overview")
