from rest_framework import serializers
from .models import Task, Comment, Attachment
class TaskSerializer(serializers.ModelSerializer):
    class Meta: model = Task; fields = "__all__"; read_only_fields=("created_by",)
class CommentSerializer(serializers.ModelSerializer):
    class Meta: model = Comment; fields = "__all__"; read_only_fields=("author",)
class AttachmentSerializer(serializers.ModelSerializer):
    class Meta: model = Attachment; fields = "__all__"; read_only_fields=("uploaded_by",)
