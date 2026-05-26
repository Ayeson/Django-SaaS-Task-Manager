from .models import Organization, Membership

class CurrentOrganizationMiddleware:
    """Attach request.organization from subdomain or session."""
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request):
        org = None
        host = request.get_host().split(":")[0]
        sub = host.split(".")[0] if host.count(".") >= 1 else None
        if sub and sub not in ("www", "localhost", "127", "lvh"):
            org = Organization.objects.filter(slug=sub).first()
        if not org and request.user.is_authenticated:
            org_id = request.session.get("org_id")
            if org_id:
                org = Organization.objects.filter(id=org_id, memberships__user=request.user).first()
            if not org:
                m = Membership.objects.filter(user=request.user).select_related("organization").first()
                if m:
                    org = m.organization
                    request.session["org_id"] = org.id
        request.organization = org
        return self.get_response(request)
