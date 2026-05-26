from django import forms
from .models import Organization
class OrgForm(forms.ModelForm):
    class Meta:
        model = Organization
        fields = ("name",)
