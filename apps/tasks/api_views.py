from rest_framework import viewsets
from .models import Task, Comment, Attachment
from .serializers import TaskSerializer, CommentSerializer, AttachmentSerializer

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    search_fields = ("title","description")
    filterset_fields = ("status","priority","project")
    def get_queryset(self):
        return Task.objects.filter(project__organization=getattr(self.request,"organization",None))
    def perform_create(self, s): s.save(created_by=self.request.user)

class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    def get_queryset(self):
        return Comment.objects.filter(task__project__organization=getattr(self.request,"organization",None))
    def perform_create(self, s): s.save(author=self.request.user)

class AttachmentViewSet(viewsets.ModelViewSet):
    serializer_class = AttachmentSerializer
    def get_queryset(self):
        return Attachment.objects.filter(task__project__organization=getattr(self.request,"organization",None))
    def perform_create(self, s): s.save(uploaded_by=self.request.user)
