# paginator — пагинация


> Самостоятельный пакет и отдельный git-репозиторий. Остальные модули не нужны.

Единая пагинация списков: размер страницы, счётчик, номера страниц и переходы
в двух режимах — HTMX (без перезагрузки) и обычные ссылки.

## Возможности

- Режимы `htmx` и `simple`.
- Размеры страницы 10/25/50/100 (настраиваются).
- Сохранение фильтров и сортировки в URL.
- Спиннер загрузки, elided-диапазон страниц (`1 … 4 5 6 … 20`).
- Безопасный разбор `page`/`per_page`: мусор и чужие значения игнорируются.
- Собственный CSS пагинации (адаптируется под Bootstrap-переменные).

## Состав

```text
django_modules/paginator/
├── config.py             # PaginatorConfig
├── mixins.py             # PaginationMixin
├── utils/validators.py   # PaginatorValidators
├── templates/paginator/
│   ├── components/pagination.html
│   ├── components/pagination-htmx.html
│   ├── components/pagination-simple.html
│   └── blocks/loader.html
└── static/paginator/css/pagination.css
```

## Установка

```bash
# только этот модуль, без остальных
pip install -e "D:\Vlad\Projects\Python\django-modules\paginator"
```

Или из git:

```bash
pip install "django-module-paginator @ git+https://github.com/Vlad-Korolev/django-module-paginator.git@v1.0.0"
```

```python
INSTALLED_APPS += ["django_modules.paginator"]
```

CSS:

```django
<link href="{% static 'paginator/css/pagination.css' %}" rel="stylesheet">
```

CSS использует Bootstrap-переменные и опциональные `--dm-*`; без них
пагинация выглядит как стандартная Bootstrap.

## Использование

```python
from django.views.generic import ListView
from django_modules.filters import FilterMixin
from django_modules.paginator import PaginationMixin

class PrefixListView(FilterMixin, PaginationMixin, ListView):
    model = Prefix
    template_name = "ipam/prefix_list.html"
    paginate_by = 25
    paginate_mode = "htmx"
    paginate_target = "#list-table-container"

    def get(self, request, *args, **kwargs):
        if response := self.handle_filters(request):
            return response
        resolved = self.resolve_filters()
        self.object_list = self.apply_filters(self.get_queryset(), resolved)
        self.add_paginator(self.object_list)
        return self.render_to_response(self.get_context_data())
```

Проще — вызвать `add_paginator()` в `get_context_data()`:

```python
def get_context_data(self, **kwargs):
    context = super().get_context_data(**kwargs)
    context["pagination"] = self.add_paginator(self.object_list)
    return context
```

`add_paginator()` возвращает `PaginatorConfig` и складывает его в контекст:
`pagination` (или `pagination_0`, `pagination_1`, … при нескольких таблицах),
`items` — текущая страница.

В шаблоне:

```django
{% include "paginator/components/pagination.html" with config=pagination %}
```

`pagination.html` сам выбирает `pagination-htmx.html` или
`pagination-simple.html` по `config.mode`.

## Атрибуты `PaginationMixin`

| Атрибут | По умолчанию | Назначение |
|---|---|---|
| `paginate_by` | `25` | Размер страницы |
| `paginate_mode` | `"htmx"` | `htmx` или `simple` |
| `paginate_target` | `#list-table-container` | HTMX-цель |
| `paginate_include` | `""` | `hx-include`; пусто — фильтры уже в `page_url` |
| `paginate_loader` | `True` | Показывать спиннер |
| `per_page_options` | `(10, 25, 50, 100)` | Допустимые размеры |
| `per_page_param` | `"per_page"` | Имя GET-параметра |
| `page_param` | `"page"` | Имя GET-параметра |

`add_paginator(queryset, **kwargs)` принимает переопределения:
`mode`, `target`, `include`, `loader`, `page_url`, `sort`.

## `PaginatorConfig`

Поля: `mode`, `page_url`, `target`, `include`, `sort`, `is_paginated`,
`page_obj`, `paginator`, `elided_page_range`, `ELLIPSIS`, `per_page`,
`per_page_options`, `loader`. `as_dict()` отбрасывает `None`, чтобы шаблон
не получал лишние ключи.

## `PaginatorValidators`

- `resolve_per_page(request, param=..., default=..., allowed=...)` — только
  значения из whitelist;
- `resolve_page_number(request, param=..., default=1)` — только
  положительные целые;
- `get_page_or_first(paginator, page_number)` — откат на первую страницу
  при `EmptyPage`/`PageNotAnInteger`.

## URL и фильтры

`page_url` собирается из `request.path` и текущего `GET` без `page` и
`per_page`; пустые значения фильтров удаляются. Поэтому пагинация сохраняет
`q`, `sort`, `f_*`.

Если фильтры передаются через `hx-include`, задайте `paginate_include` —
тогда query не дублируется в `page_url`.

## Требования

- Django ≥ 4.2;
- Bootstrap 5.3 — для стилей;
- HTMX 1.9+ — только для `mode="htmx"`.

## Тесты

```bash
pytest tests/test_paginator.py
```

## Миграция из `apps.extensions`

Импорты: `apps.extensions.paginator...` → `django_modules.paginator...`.

Старые пути шаблонов:

| Было | Стало |
|---|---|
| `paginator/pagination.html` | `paginator/components/pagination.html` |
| `paginator/htmx/pagination.html` | `paginator/components/pagination-htmx.html` |
| `paginator/htmx/loader.html` | `paginator/blocks/loader.html` |
| `paginator/simple/pagination.html` | `paginator/components/pagination-simple.html` |

## Ограничения

- Миксин рассчитан на `TemplateView`-совместимый `get_context_data()`.
- `mode="simple"` делает полную перезагрузку страницы.
- Счётчик `start_index–end_index` требует непустую страницу.
