from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.services import paginate
from apps.projects.constants import PROJECTS_PER_PAGE
from apps.projects.forms import ProjectForm
from apps.projects.models import Project


def project_list(request):
    query = request.GET.get("q", "")
    projects = Project.objects.select_related("owner").prefetch_related(
        "participants"
    )
    if query:
        projects = projects.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    page_obj = paginate(request, projects, PROJECTS_PER_PAGE)
    return render(request, "projects/project_list.html", {
        "page_obj": page_obj,
        "query": query,
    })


def project_detail(request, project_id):
    project = get_object_or_404(
        Project.objects.select_related("owner").prefetch_related(
            "participants"
        ),
        pk=project_id,
    )
    return render(
        request,
        "projects/project_detail.html",
        {"project": project},
    )


@login_required
def project_create(request):
    form = ProjectForm(request.POST or None)
    if form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        messages.success(request, "Проект создан!")
        return redirect("projects:project_detail", project.pk)
    return render(request, "projects/project_form.html", {"form": form})


@login_required
def project_edit(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        messages.error(request, "Нет прав для редактирования.")
        return redirect("projects:project_detail", project_id)
    form = ProjectForm(request.POST or None, instance=project)
    if form.is_valid():
        form.save()
        messages.success(request, "Проект обновлён!")
        return redirect("projects:project_detail", project_id)
    return render(
        request,
        "projects/project_form.html",
        {"form": form, "project": project},
    )


@login_required
def join_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.participants.filter(pk=request.user.pk).exists():
        project.participants.remove(request.user)
        messages.info(request, "Вы покинули проект.")
    else:
        project.participants.add(request.user)
        messages.success(request, "Вы вступили в проект!")
    return redirect("projects:project_detail", project_id)


@login_required
def complete_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner != request.user:
        messages.error(request, "Нет прав.")
        return redirect("projects:project_detail", project_id)
    project.status = Project.Status.CLOSED
    project.save()
    messages.success(request, "Проект завершён!")
    return redirect("projects:project_detail", project_id)


@login_required
def favorites(request):
    projects = request.user.favorites.select_related(
        "owner"
    ).prefetch_related("participants")
    page_obj = paginate(request, projects, PROJECTS_PER_PAGE)
    return render(request, "projects/favorites.html", {
        "page_obj": page_obj,
        "projects": page_obj,
    })
