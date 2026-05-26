"""Celery tasks (deadline reminders)."""
from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from .models import Task

@shared_task
def send_due_soon_reminders():
    soon = timezone.now() + timedelta(hours=24)
    qs = Task.objects.filter(due_date__lte=soon, due_date__gte=timezone.now()).exclude(status="completed")
    return qs.count()
