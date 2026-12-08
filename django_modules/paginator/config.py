# django_modules/paginator/config.py

"""
Конфигурация пагинатора для приложения paginator.
"""

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class PaginatorConfig:
    """
    Конфигурация пагинации.

    Attributes:
        mode: Режим работы ("htmx" или "simple").
        page_url: URL для запросов пагинации.
        target: HTMX-цель для обновления (только для mode="htmx").
        include: Селекторы для hx-include (только для mode="htmx").
        sort: Параметр сортировки для сохранения в URL.
        is_paginated: True, если страниц больше одной.
        page_obj: Объект текущей страницы (Page).
        paginator: Объект Paginator.
        elided_page_range: Диапазон страниц с многоточиями.
        ELLIPSIS: Строка-многоточие для сравнения в шаблоне.
        per_page: Текущее количество объектов на странице.
        per_page_options: Список вариантов для select.
        loader: Показывать спиннер загрузки (только для mode="htmx").
    """

    # Режим
    mode: str = "htmx"
    """Режим: ``"htmx"`` или ``"simple"``."""

    # URL и HTMX
    page_url: str = ""
    """URL для запросов (например ``/locations/rooms/``)."""

    target: str = "#list-table-container"
    """HTMX-цель для обновления (только для mode="htmx")."""

    include: str = ""
    """Селекторы для ``hx-include`` (только для mode="htmx")."""

    sort: str = ""
    """Параметр сортировки (например ``name`` или ``-name``)."""

    # Данные пагинации (заполняются миксином)
    is_paginated: bool = False
    """True, если страниц больше одной."""

    page_obj: Any = None
    """Объект текущей страницы (Page)."""

    paginator: Any = None
    """Объект Paginator."""

    elided_page_range: list = field(default_factory=list)
    """Диапазон страниц с многоточиями."""

    ELLIPSIS: str = ""
    """Строка-многоточие (``Paginator.ELLIPSIS``)."""

    per_page: int = 25
    """Количество объектов на странице."""

    per_page_options: list = field(default_factory=lambda: [10, 25, 50, 100])
    """Варианты выбора количества объектов."""

    # Отображение
    loader: bool = True
    """Показывать спиннер загрузки при HTMX-запросе."""

    def as_dict(self) -> dict:
        """Возвращает словарь для передачи в шаблон."""
        result = {}
        for field_name in self.__dataclass_fields__:
            value = getattr(self, field_name)
            if value is not None:
                result[field_name] = value
        return result
