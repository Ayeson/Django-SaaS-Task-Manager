from django import forms
from .models import Task

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ("project","title","description","status","priority","assignees","due_date")
        widgets = {
            "due_date": forms.DateTimeInput(attrs={
                "type": "datetime-local",
                "class": "form-control",
            }),
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "project": forms.Select(attrs={"class": "form-control"}),
            "status": forms.Select(attrs={"class": "form-control"}),
            "priority": forms.Select(attrs={"class": "form-control"}),
            "assignees": forms.CheckboxSelectMultiple(),
        }
