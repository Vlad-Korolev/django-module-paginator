# django_modules/paginator/mixins.py
from django.core.paginator import Paginator as DjangoPaginator

from .config import PaginatorConfig
from .utils import PaginatorValidators


class PaginationMixin:
    """Пагинация списка: размер страницы, режим HTMX или обычные ссылки.

    Атрибуты класса (переопределяются во вьюхе):

    * ``paginate_by`` — размер страницы по умолчанию;
    * ``paginate_mode`` — ``"htmx"`` или ``"simple"``;
    * ``paginate_target`` — HTMX-цель, куда подставляется список;
    * ``paginate_include`` — селекторы для ``hx-include`` (пусто — фильтры
      уже в ``page_url``);
    * ``paginate_loader`` — показывать спиннер;
    * ``per_page_options`` — допустимые размеры страницы;
    * ``per_page_param`` / ``page_param`` — имена GET-параметров.

    Требует ``TemplateView``-совместимый ``super().get_context_data()``.
    """

    paginate_by: int = 25
    paginate_mode: str = "htmx"
    paginate_target: str = "#list-table-container"
    paginate_include: str = ""
    paginate_loader: bool = True
    per_page_options: tuple[int, ...] = (10, 25, 50, 100)
    per_page_param: str = "per_page"
    page_param: str = "page"

    def add_paginator(self, queryset, **kwargs):
        mode = kwargs.get("mode", self.paginate_mode)
        target = kwargs.get("target", self.paginate_target)
        include = kwargs.get("include", self.paginate_include)
        loader = kwargs.get("loader", self.paginate_loader)

        per_page = PaginatorValidators.resolve_per_page(
            self.request,
            param=self.per_page_param,
            default=self.paginate_by,
            allowed=self.per_page_options,
        )
        page_number = self.request.GET.get(self.page_param, 1)

        paginator = DjangoPaginator(queryset, per_page)
        page_obj = PaginatorValidators.get_page_or_first(paginator, page_number)

        page_range = paginator.get_elided_page_range(page_obj.number, on_each_side=2, on_ends=1)

        params = self.request.GET.copy()
        params.pop(self.page_param, None)
        params.pop(self.per_page_param, None)
        # Пустые значения фильтров не должны раздувать URL пагинации.
        for key in list(params.keys()):
            values = params.getlist(key)
            if all(not str(value).strip() for value in values):
                params.pop(key, None)

        base_url = kwargs.get("page_url", self.request.path)
        # Если фильтры передаются через hx-include, не дублируем их в URL.
        if include:
            page_url = base_url
        else:
            page_url = f"{base_url}?{params.urlencode()}" if params else base_url

        config = PaginatorConfig(
            mode=mode,
            page_url=page_url,
            target=target,
            include=include,
            sort=kwargs.get("sort", ""),
            is_paginated=paginator.num_pages > 1,
            page_obj=page_obj,
            paginator=paginator,
            elided_page_range=page_range,
            ELLIPSIS=DjangoPaginator.ELLIPSIS,
            per_page=per_page,
            per_page_options=self.per_page_options,
            loader=loader,
        )

        if not hasattr(self, "_pagination_configs"):
            self._pagination_configs = []
        self._pagination_configs.append(config)

        return config

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if hasattr(self, "_pagination_configs"):
            for i, config in enumerate(self._pagination_configs):
                key = f"pagination_{i}" if len(self._pagination_configs) > 1 else "pagination"
                context[key] = config.as_dict()
                if len(self._pagination_configs) == 1:
                    context["items"] = config.page_obj
        return context
