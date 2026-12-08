# django_modules/paginator/__init__.py
"""Пагинация: конфигурация, миксин и валидаторы параметров."""
__version__ = "1.0.0"


from .config import PaginatorConfig
from .mixins import PaginationMixin
from .utils import PaginatorValidators

__all__ = [
    "PaginationMixin",
    "PaginatorConfig",
    "PaginatorValidators",
]
