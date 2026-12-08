# django_modules/paginator/apps.py
"""AppConfig расширения paginator."""

from django.apps import AppConfig


class PaginatorAppConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "django_modules.paginator"
    label = "paginator"
    verbose_name = "Пагинация"


# Историческое имя из DocBox2 — чтобы старые INSTALLED_APPS не ломались.
PaginatorConfig = PaginatorAppConfig
