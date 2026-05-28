from django.urls import path

from . import views

app_name = "projects"

urlpatterns = [
    path("", views.project_list, name="project_list"),
    path(
        "projects/<int:project_id>/",
        views.project_detail,
        name="project_detail",
    ),
    path("projects/create/", views.project_create, name="project_create"),
    path(
        "projects/<int:project_id>/edit/",
        views.project_edit,
        name="project_edit",
    ),
    path(
        "projects/<int:project_id>/join/",
        views.join_project,
        name="join_project",
    ),
    path("favorites/", views.favorites, name="favorites"),
    path(
        "projects/<int:project_id>/complete/",
        views.complete_project,
        name="complete_project",
    ),
]
