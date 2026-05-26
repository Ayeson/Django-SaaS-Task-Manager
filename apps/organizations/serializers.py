from rest_framework import serializers
from .models import Organization, Membership
class OrgSerializer(serializers.ModelSerializer):
    class Meta: model = Organization; fields = ("id","name","slug","plan","created_at")
class MembershipSerializer(serializers.ModelSerializer):
    class Meta: model = Membership; fields = ("id","organization","user","role")
