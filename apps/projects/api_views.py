from rest_framework import viewsets
from .models import Project, Label
from .serializers import ProjectSerializer, LabelSerializer

class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    search_fields = ("name","description")
    filterset_fields = ("priority",)
    def get_queryset(self):
        return Project.objects.filter(organization=getattr(self.request,"organization",None))
    def perform_create(self, serializer):
        serializer.save(organization=self.request.organization, created_by=self.request.user)

class LabelViewSet(viewsets.ModelViewSet):
    serializer_class = LabelSerializer
    def get_queryset(self):
        return Label.objects.filter(organization=getattr(self.request,"organization",None))
    def perform_create(self, serializer):
        serializer.save(organization=self.request.organization)
