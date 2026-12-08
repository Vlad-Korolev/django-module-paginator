# paginator/apps.py
"""AppConfig расширения paginator."""

from django.apps import AppConfig


class PaginatorAppConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = __package__
    label = "paginator"
    verbose_name = "Пагинация"


# Историческое имя из DocBox2 — чтобы старые INSTALLED_APPS не ломались.
PaginatorConfig = PaginatorAppConfig

