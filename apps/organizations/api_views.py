from rest_framework import viewsets
from .models import Organization, Membership
from .serializers import OrgSerializer, MembershipSerializer

class OrgViewSet(viewsets.ModelViewSet):
    serializer_class = OrgSerializer
    def get_queryset(self):
        return Organization.objects.filter(memberships__user=self.request.user).distinct()
    def perform_create(self, serializer):
        org = serializer.save(owner=self.request.user)
        Membership.objects.create(organization=org, user=self.request.user, role=Membership.Role.OWNER)

class MembershipViewSet(viewsets.ModelViewSet):
    serializer_class = MembershipSerializer
    def get_queryset(self):
        return Membership.objects.filter(organization__memberships__user=self.request.user).distinct()
