import json
import csv
from datetime import datetime, timedelta
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.http import HttpResponse
from django.utils import timezone
from apps.projects.models import Project
from apps.tasks.models import Task, Status, Activity

def landing(request): return render(request, "landing.html")
def features(request): return render(request, "features.html")
def contact(request): return render(request, "contact.html")

@login_required
def overview(request):
    org = request.organization
    projects = Project.objects.filter(organization=org) if org else Project.objects.none()
    tasks = Task.objects.filter(project__organization=org) if org else Task.objects.none()
    labels, values = [], []
    for k, label in Status.choices:
        labels.append(label); values.append(tasks.filter(status=k).count())
    return render(request, "dashboard/overview.html", {
        "project_count": projects.count(),
        "task_count": tasks.count(),
        "completed": tasks.filter(status=Status.COMPLETED).count(),
        "chart_labels": json.dumps(labels),
        "chart_values": json.dumps(values),
        "recent_tasks": tasks.order_by("-created_at")[:8],
    })

@login_required
def analytics(request):
    org = request.organization
    if not org:
        return render(request, "dashboard/analytics.html")
    
    # Get date range from query params or default to this month
    today = timezone.now()
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if not start_date:
        start_date = today.replace(day=1)
    else:
        start_date = datetime.strptime(start_date, '%Y-%m-%d')
    
    if not end_date:
        if today.month == 12:
            end_date = today.replace(year=today.year+1, month=1, day=1) - timedelta(days=1)
        else:
            end_date = today.replace(month=today.month+1, day=1) - timedelta(days=1)
    else:
        end_date = datetime.strptime(end_date, '%Y-%m-%d')
    
    # Fetch data for date range
    tasks = Task.objects.filter(
        project__organization=org,
        created_at__date__gte=start_date.date(),
        created_at__date__lte=end_date.date()
    )
    
    completed_tasks = tasks.filter(status=Status.COMPLETED)
    active_tasks = tasks.exclude(status=Status.COMPLETED)
    
    projects = Project.objects.filter(organization=org)
    team_members = set()
    for project in projects:
        team_members.update(project.members.all())
    
    # Chart data - tasks by day
    chart_dates = []
    chart_values = []
    current = start_date.date()
    while current <= end_date.date():
        day_tasks = tasks.filter(created_at__date=current).count()
        chart_dates.append(current.strftime('%a'))
        chart_values.append(day_tasks)
        current += timedelta(days=1)
    
    return render(request, "dashboard/analytics.html", {
        "tasks_completed": completed_tasks.count(),
        "tasks_active": active_tasks.count(),
        "team_members": len(team_members),
        "total_tasks": tasks.count(),
        "chart_dates": json.dumps(chart_dates[-7:]),
        "chart_values": json.dumps(chart_values[-7:]),
        "start_date": start_date.strftime('%Y-%m-%d'),
        "end_date": end_date.strftime('%Y-%m-%d'),
        "recent_tasks": tasks.order_by("-created_at")[:5],
    })

@login_required
def export_analytics(request):
    org = request.organization
    if not org:
        return HttpResponse("Unauthorized", status=401)
    
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if not start_date:
        today = timezone.now()
        start_date = today.replace(day=1).date()
    else:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    
    if not end_date:
        today = timezone.now()
        if today.month == 12:
            end_date = (today.replace(year=today.year+1, month=1, day=1) - timedelta(days=1)).date()
        else:
            end_date = (today.replace(month=today.month+1, day=1) - timedelta(days=1)).date()
    else:
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    # Fetch tasks
    tasks = Task.objects.filter(
        project__organization=org,
        created_at__date__gte=start_date,
        created_at__date__lte=end_date
    ).select_related('project', 'created_by')
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="analytics_{start_date}_to_{end_date}.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Task ID', 'Title', 'Project', 'Status', 'Priority', 'Created By', 'Created Date', 'Due Date'])
    
    for task in tasks:
        writer.writerow([
            task.id,
            task.title,
            task.project.name,
            task.get_status_display(),
            task.get_priority_display(),
            task.created_by.email,
            task.created_at.strftime('%Y-%m-%d %H:%M'),
            task.due_date.strftime('%Y-%m-%d') if task.due_date else '',
        ])
    
    return response

@login_required
def calendar(request): return render(request, "dashboard/calendar.html")
@login_required
def team(request): return render(request, "dashboard/team.html")
@login_required
def settings_page(request): return render(request, "dashboard/settings.html")
