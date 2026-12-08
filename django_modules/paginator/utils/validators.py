# django_modules/paginator/utils/validators.py


from django.core.paginator import EmptyPage, PageNotAnInteger


class PaginatorValidators:
    """
    Валидаторы параметров пагинации.

    Статические методы — класс не хранит состояние,
    выступает как пространство имён.
    """

    @staticmethod
    def resolve_per_page(request, *, param, default, allowed):
        """
        Возвращает безопасное значение per_page из GET-параметров.

        Принимает только значения из `allowed` (whitelist).
        Всё остальное — нечисловое, 0, отрицательное, огромное, чужое —
        игнорируется, возвращается `default`.

        Args:
            request: HttpRequest
            param: имя GET-параметра (например, "per_page")
            default: значение по умолчанию (например, paginate_by)
            allowed: список допустимых значений (например, [10, 25, 50, 100])

        Returns:
            int — безопасное значение per_page
        """
        raw = request.GET.get(param)
        if raw is None:
            return default
        try:
            value = int(raw)
        except (TypeError, ValueError):
            return default
        if value in allowed:
            return value
        return default

    @staticmethod
    def resolve_page_number(request, *, param, default=1):
        """
        Возвращает номер страницы из GET-параметров.

        Принимает только целые положительные числа.
        Всё остальное — fallback на `default`.

        Args:
            request: HttpRequest
            param: имя GET-параметра (обычно "page")
            default: значение по умолчанию (обычно 1)

        Returns:
            int — безопасный номер страницы
        """
        raw = request.GET.get(param)
        if raw is None:
            return default
        try:
            value = int(raw)
        except (TypeError, ValueError):
            return default
        if value < 1:
            return default
        return value

    @staticmethod
    def get_page_or_first(paginator, page_number):
        """
        Возвращает страницу пагинатора, откатываясь на первую при ошибке.

        Ловит только ожидаемые исключения (EmptyPage, PageNotAnInteger),
        не маскирует чужие баги.

        Args:
            paginator: DjangoPaginator
            page_number: int или строка

        Returns:
            Page
        """
        try:
            return paginator.page(page_number)
        except (EmptyPage, PageNotAnInteger):
            return paginator.page(1)
