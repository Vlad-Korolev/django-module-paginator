"""Тесты расширения paginator: валидаторы, миксин и шаблоны."""

from django.core.paginator import Paginator
from django.template.loader import render_to_string
from django.test import RequestFactory
from django.views.generic import TemplateView

from django_modules.paginator import (
    PaginationMixin,
    PaginatorConfig,
    PaginatorValidators,
)


def test_resolve_per_page_whitelist():
    request = RequestFactory().get("/", {"per_page": "50"})
    assert (
        PaginatorValidators.resolve_per_page(
            request, param="per_page", default=25, allowed=(10, 25, 50)
        )
        == 50
    )

    request = RequestFactory().get("/", {"per_page": "999"})
    assert (
        PaginatorValidators.resolve_per_page(
            request, param="per_page", default=25, allowed=(10, 25, 50)
        )
        == 25
    )

    request = RequestFactory().get("/", {"per_page": "abc"})
    assert (
        PaginatorValidators.resolve_per_page(
            request, param="per_page", default=25, allowed=(10, 25, 50)
        )
        == 25
    )


def test_get_page_or_first():
    paginator = Paginator(list(range(30)), 10)

    assert PaginatorValidators.get_page_or_first(paginator, 2).number == 2
    assert PaginatorValidators.get_page_or_first(paginator, 999).number == 1
    assert PaginatorValidators.get_page_or_first(paginator, "abc").number == 1


class DemoView(PaginationMixin, TemplateView):
    paginate_by = 10
    template_name = "unused.html"


def test_add_paginator_builds_config_and_keeps_query():
    view = DemoView()
    view.request = RequestFactory().get(
        "/items/", {"page": "2", "per_page": "10", "q": "x", "page_size": ""}
    )

    config = view.add_paginator(list(range(35)))

    assert isinstance(config, PaginatorConfig)
    assert config.per_page == 10
    assert config.page_obj.number == 2
    assert config.is_paginated is True
    assert "q=x" in config.page_url
    assert "page=2" not in config.page_url
    assert "page_size" not in config.page_url


def test_get_context_data_puts_pagination_and_items():
    view = DemoView()
    view.request = RequestFactory().get("/items/", {"per_page": "10"})
    view.add_paginator(list(range(15)))

    context = view.get_context_data()

    assert context["pagination"]["per_page"] == 10
    assert context["items"].number == 1


def test_pagination_config_as_dict_keeps_objects():
    config = PaginatorConfig()
    data = config.as_dict()

    assert "per_page_options" in data
    assert data["mode"] == "htmx"
    assert "page_obj" not in data  # None-поля не попадают в контекст


def test_htmx_pagination_template_renders_pages():
    view = DemoView()
    view.request = RequestFactory().get("/items/", {"per_page": "10"})
    config = view.add_paginator(list(range(35)))

    html = render_to_string(
        "paginator/components/pagination.html", {"config": config.as_dict()}
    )

    assert 'class="pagination-black"' in html
    assert 'hx-get="/items/?page=' in html
    assert "Показывать по:" in html
    assert "1–10 из 35" in html


def test_simple_pagination_template_renders_links():
    view = DemoView()
    view.paginate_mode = "simple"
    view.request = RequestFactory().get("/items/", {"per_page": "10"})
    config = view.add_paginator(list(range(35)))
    config.mode = "simple"

    html = render_to_string(
        "paginator/components/pagination-simple.html", {"config": config.as_dict()}
    )

    assert 'href="/items/?page=2&per_page=10"' in html
    assert "page-size-option" in html
