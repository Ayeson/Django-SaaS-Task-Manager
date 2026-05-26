from rest_framework import serializers
from .models import Project, Label
class LabelSerializer(serializers.ModelSerializer):
    class Meta: model = Label; fields = "__all__"
class ProjectSerializer(serializers.ModelSerializer):
    class Meta: model = Project; fields = "__all__"; read_only_fields=("organization","created_by")
