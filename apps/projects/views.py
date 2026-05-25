from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q

from .models import Project
from .forms import ProjectForm


def project_list(request):
    query = request.GET.get("q", "")
    projects = Project.objects.all()
    if query:
        projects = projects.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    paginator = Paginator(projects, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "projects/project_list.html", {
        "page_obj": page_obj,
        "query": query,
    })


def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    return render(request, "projects/project_detail.html", {"project": project})


@login_required
def project_create(request):
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.author = request.user
            project.save()
            messages.success(request, "Проект создан!")
            return redirect("projects:project_detail", pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, "projects/project_form.html", {"form": form})


@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.author != request.user:
        messages.error(request, "Нет прав для редактирования.")
        return redirect("projects:project_detail", pk=pk)
    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, "Проект обновлён!")
            return redirect("projects:project_detail", pk=pk)
    else:
        form = ProjectForm(instance=project)
    return render(request, "projects/project_form.html", {"form": form, "project": project})


@login_required
def join_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.user in project.participants.all():
        project.participants.remove(request.user)
        messages.info(request, "Вы покинули проект.")
    else:
        project.participants.add(request.user)
        messages.success(request, "Вы вступили в проект!")
    return redirect("projects:project_detail", pk=pk)


@login_required
def complete_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.author != request.user:
        messages.error(request, "Нет прав.")
        return redirect("projects:project_detail", pk=pk)
    project.status = Project.Status.COMPLETED
    project.save()
    messages.success(request, "Проект завершён!")
    return redirect("projects:project_detail", pk=pk)


@login_required
def favorites(request):
    projects = request.user.favorites.all()
    paginator = Paginator(projects, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "projects/favorites.html", {
        "page_obj": page_obj,
        "projects": page_obj,
    })