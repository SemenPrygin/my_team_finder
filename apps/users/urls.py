from django.urls import path

from . import views

app_name = "users"

urlpatterns = [
    path("", views.user_list, name="user_list"),
    path("<int:pk>/", views.user_detail, name="user_detail"),
    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    path(
        "password/change/",
        views.password_change,
        name="password_change",
    ),
    path(
        "favorites/<int:pk>/toggle/",
        views.toggle_favorite,
        name="toggle_favorite",
    ),
]
