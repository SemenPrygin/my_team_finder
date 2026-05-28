from django.contrib import messages
from django.contrib.auth import (
    login,
    logout,
    update_session_auth_hash,
)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.services import paginate
from apps.projects.models import Project
from apps.users.constants import USERS_PER_PAGE
from apps.users.forms import (
    CustomPasswordChangeForm,
    ProfileEditForm,
    RegisterForm,
)
from apps.users.models import User

BACKEND = "apps.users.backends.EmailBackend"


def user_list(request):
    users = User.objects.all().order_by("-id")
    filter_type = request.GET.get("filter", "")

    if filter_type and request.user.is_authenticated:
        if filter_type == "fav_authors":
            # Авторы избранных проектов
            users = users.filter(
                owned_projects__in=request.user.favorites.all()
            ).distinct()
        elif filter_type == "participating_authors":
            # Авторы проектов, в которых я участвую
            users = users.filter(
                owned_projects__in=request.user.participated_projects.all()
            ).distinct()
        elif filter_type == "like_my_projects":
            # Пользователи, которым нравятся мои проекты
            users = users.filter(
                favorites__in=request.user.owned_projects.all()
            ).distinct()
        elif filter_type == "my_participants":
            # Участники моих проектов
            users = users.filter(
                participated_projects__in=request.user.owned_projects.all()
            ).distinct()

    page_obj = paginate(request, users, USERS_PER_PAGE)
    return render(request, "users/user_list.html", {
        "page_obj": page_obj,
        "filter_type": filter_type,
    })


def user_detail(request, pk):
    profile_user = get_object_or_404(User, pk=pk)
    return render(
        request,
        "users/user_detail.html",
        {"profile_user": profile_user},
    )


def register(request):
    if request.user.is_authenticated:
        return redirect("projects:project_list")
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user, backend=BACKEND)
        messages.success(request, "Добро пожаловать!")
        return redirect("users:login")
    return render(request, "users/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("projects:project_list")
    form = AuthenticationForm(request, data=request.POST or None)
    if form.is_valid():
        login(request, form.get_user(), backend=BACKEND)
        next_url = request.GET.get("next", "")
        return redirect(next_url if next_url else "projects:project_list")
    return render(request, "users/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("projects:project_list")


@login_required
def profile_edit(request):
    form = ProfileEditForm(
        request.POST or None,
        request.FILES or None,
        instance=request.user,
    )
    if form.is_valid():
        form.save()
        messages.success(request, "Профиль обновлён")
        return redirect("users:user_detail", pk=request.user.pk)
    return render(request, "users/profile_edit.html", {"form": form})


@login_required
def password_change(request):
    form = CustomPasswordChangeForm(request.user, request.POST or None)
    if form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Пароль успешно изменён")
        return redirect("users:user_detail", pk=request.user.pk)
    return render(
        request,
        "users/password_change.html",
        {"form": form},
    )


@login_required
def toggle_favorite(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.user.favorites.filter(pk=project.pk).exists():
        request.user.favorites.remove(project)
    else:
        request.user.favorites.add(project)
    return redirect("projects:project_detail", pk)
