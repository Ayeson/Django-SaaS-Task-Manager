from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .models import Project
from .forms import ProjectForm

@login_required
def project_list(request):
    qs = Project.objects.filter(organization=request.organization) if request.organization else Project.objects.none()
    return render(request, "projects/list.html", {"projects": qs})

@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk, organization=request.organization)
    return render(request, "projects/detail.html", {"project": project})

@login_required
def project_create(request):
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            p = form.save(commit=False)
            p.organization = request.organization
            p.created_by = request.user
            p.save()
            form.save_m2m()
            return redirect("projects:detail", pk=p.pk)
    else:
        form = ProjectForm()
    return render(request, "projects/form.html", {"form": form, "action": "Create"})

@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk, organization=request.organization)
    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            return redirect("projects:detail", pk=project.pk)
    else:
        form = ProjectForm(instance=project)
    return render(request, "projects/form.html", {"form": form, "project": project, "action": "Edit"})

@login_required
@require_POST
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk, organization=request.organization)
    project.delete()
    return redirect("projects:list")
