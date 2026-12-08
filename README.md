# paginator — пагинация

> Готовое к копированию Django-приложение: папка `paginator/` копируется в `apps/modules/paginator/`.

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
paginator/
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

## Копирование в проект

Скопируйте папку `paginator/` из этого репозитория в `apps/modules/paginator/`
проекта:

```powershell
Copy-Item -Recurse ".\paginator" "D:\path\to\project\apps\modules\paginator"
```

`apps/modules/__init__.py` — пустой файл (создайте, если его нет).

```python
INSTALLED_APPS += ["apps.modules.paginator"]
```

Импорты в проекте:

```python
from apps.modules.paginator import ...
```

`AppConfig.name` вычисляется через `__package__`, поэтому приложение работает
по любому пути: важно, чтобы импорт и запись в `INSTALLED_APPS` совпадали.

## Использование

```python
from django.views.generic import ListView
from apps.modules.paginator import PaginationMixin

class PrefixListView(PaginationMixin, ListView):
    model = Prefix
    template_name = "ipam/prefix_list.html"
    paginate_by = 25
    paginate_mode = "htmx"
    paginate_target = "#list-table-container"
```

`add_paginator()` вызывается в `get_context_data()`:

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
pip install -r requirements-dev.txt
pytest tests/test_paginator.py
```

## Миграция из `apps.extensions`

Импорты: `apps.extensions.paginator...` → `apps.modules.paginator...`.

Старые пути шаблонов:

| Было | Стало |
|---|---|
| `paginator/pagination.html` | `paginator/components/pagination.html` |
| `paginator/htmx/pagination.html` | `paginator/components/pagination-htmx.html` |
| `paginator/htmx/loader.html` | `paginator/blocks/loader.html` |
| `paginator/simple/pagination.html` | `paginator/components/pagination-simple.html` |

## Обновление копии

1. Возьмите новый тег в этом репозитории.
2. Сравните папку модуля с копией в проекте.
3. Перенесите изменения, сохранив локальные правки проекта.
4. Обновите `UPSTREAM.md` в копии и прогоните тесты проекта.

## Ограничения

- Миксин рассчитан на `TemplateView`-совместимый `get_context_data()`.
- `mode="simple"` делает полную перезагрузку страницы.
- Счётчик `start_index–end_index` требует непустую страницу.

