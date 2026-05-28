"""Общие сервисы проекта, переиспользуемые в разных приложениях."""

from django.core.paginator import Page, Paginator
from django.http import HttpRequest


def paginate(request: HttpRequest, queryset, per_page: int) -> Page:
    """Возвращает страницу пагинации для queryset.

    Номер страницы берётся из GET-параметра ?page=.
    Используется во вьюхах вместо дублирования логики Paginator.
    """
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get("page")
    return paginator.get_page(page_number)
