"""Общие валидаторы проекта."""

from django import forms


def validate_github_url(url: str) -> None:
    """Проверяет, что непустая ссылка ведёт на github.com."""
    if url and "github.com" not in url:
        raise forms.ValidationError("Ссылка должна вести на github.com")
