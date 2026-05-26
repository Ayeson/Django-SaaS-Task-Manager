from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .models import Task, Status, Activity
from .forms import TaskForm

@login_required
def kanban(request):
    tasks = Task.objects.filter(project__organization=request.organization) if request.organization else Task.objects.none()
    columns = [{"key": key, "label": label, "tasks": list(tasks.filter(status=key))} for key, label in Status.choices]
    return render(request, "tasks/kanban.html", {"columns": columns})

@login_required
def task_create(request):
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            t = form.save(commit=False)
            t.created_by = request.user
            t.save(); form.save_m2m()
            Activity.objects.create(task=t, actor=request.user, verb="created task")
            return redirect("tasks:kanban")
    else:
        form = TaskForm()
    return render(request, "tasks/form.html", {"form": form})

@login_required
@require_POST
def task_move(request, pk):
    task = get_object_or_404(Task, pk=pk, project__organization=request.organization)
    new_status = request.POST.get("status")
    if new_status in dict(Status.choices):
        task.status = new_status
        task.save(update_fields=["status","updated_at"])
        Activity.objects.create(task=task, actor=request.user, verb=f"moved to {new_status}")
    return JsonResponse({"ok": True})
