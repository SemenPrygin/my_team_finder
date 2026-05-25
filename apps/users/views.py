from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from apps.users.models import User
from .forms import RegisterForm, ProfileEditForm, CustomPasswordChangeForm
from django.core.paginator import Paginator


def user_list(request):
    users = User.objects.all().order_by("-id")
    filter_type = request.GET.get("filter", "")

    if filter_type and request.user.is_authenticated:
        if filter_type == "fav_authors":
            # Авторы избранных проектов
            users = users.filter(
                own_projects__in=request.user.favorites.all()
            ).distinct()
        elif filter_type == "participating_authors":
            # Авторы проектов, в которых я участвую
            users = users.filter(
                own_projects__in=request.user.participating_projects.all()
            ).distinct()
        elif filter_type == "like_my_projects":
            # Пользователи, которым нравятся мои проекты
            users = users.filter(
                favorites__in=request.user.own_projects.all()
            ).distinct()
        elif filter_type == "my_participants":
            # Участники моих проектов
            users = users.filter(
                participating_projects__in=request.user.own_projects.all()
            ).distinct()

    paginator = Paginator(users, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "users/user_list.html", {
        "page_obj": page_obj,
        "filter_type": filter_type,
    })


def user_detail(request, pk):
    profile_user = get_object_or_404(User, pk=pk)
    return render(request, "users/user_detail.html", {"profile_user": profile_user})


def register(request):
    if request.user.is_authenticated:
        return redirect("projects:project_list")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='apps.users.backends.EmailBackend')
            messages.success(request, "Добро пожаловать!")
            return redirect("users:login")
    else:
        form = RegisterForm()
    return render(request, "users/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("projects:project_list")
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user(), backend='apps.users.backends.EmailBackend')
            next_url = request.GET.get("next", "")
            return redirect(next_url if next_url else "projects:project_list")
    else:
        form = AuthenticationForm()
    return render(request, "users/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("projects:project_list")


@login_required
def profile_edit(request):
    if request.method == "POST":
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Профиль обновлён")
            return redirect("users:user_detail", pk=request.user.pk)
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, "users/profile_edit.html", {"form": form})


@login_required
def password_change(request):
    if request.method == "POST":
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Пароль успешно изменён")
            return redirect("users:user_detail", pk=request.user.pk)
    else:
        form = CustomPasswordChangeForm(request.user)
    return render(request, "users/password_change.html", {"form": form})


@login_required
def toggle_favorite(request, pk):
    from apps.projects.models import Project
    project = get_object_or_404(Project, pk=pk)
    if project in request.user.favorites.all():
        request.user.favorites.remove(project)
    else:
        request.user.favorites.add(project)
    return redirect("projects:project_detail", pk=pk)
