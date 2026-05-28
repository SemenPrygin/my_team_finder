from django import forms
from django.contrib.auth.forms import (
    PasswordChangeForm as BasePasswordChangeForm,
)

from apps.users.models import User


def validate_github_url(url: str) -> None:
    """Проверяет, что ссылка ведёт на github.com."""
    if url and "github.com" not in url:
        raise forms.ValidationError("Ссылка должна вести на github.com")


class RegisterForm(forms.ModelForm):
    password1 = forms.CharField(label="Пароль", widget=forms.PasswordInput)
    password2 = forms.CharField(
        label="Повторите пароль",
        widget=forms.PasswordInput,
    )

    class Meta:
        model = User
        fields = ["email", "name", "surname"]

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Пароли не совпадают")
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["name", "surname", "avatar", "phone", "github_url", "about"]

    def clean_github_url(self):
        url = self.cleaned_data.get("github_url", "")
        validate_github_url(url)
        return url


class CustomPasswordChangeForm(BasePasswordChangeForm):
    pass
