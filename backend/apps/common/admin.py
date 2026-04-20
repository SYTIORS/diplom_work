from django.contrib import admin, messages
from django.core.exceptions import FieldDoesNotExist


def model_has_field(model, field_path: str) -> bool:
    """
    Проверяет существование поля модели.
    Для lookup вида contractor__company_name проверяется корневое поле contractor.
    """
    root_field = field_path.split("__", 1)[0]

    try:
        model._meta.get_field(root_field)
        return True
    except FieldDoesNotExist:
        return False


class SafeModelAdminMixin:
    """
    Безопасный ModelAdmin, который подключает только реально существующие поля.
    Удобно, если структура моделей по ходу проекта немного менялась.
    """

    candidate_list_display = ()
    candidate_list_filter = ()
    candidate_search_fields = ()
    readonly_candidate_fields = ()
    ordering_candidate = ()
    autocomplete_candidate_fields = ()
    list_select_related_candidate = ()
    candidate_fieldsets = ()
    date_hierarchy_candidate = None

    def _list_display_item_exists(self, item: str) -> bool:
        if item == "__str__":
            return True

        if hasattr(self, item):
            return True

        if hasattr(self.model, item):
            return True

        return model_has_field(self.model, item)

    def _existing_fields(self, fields):
        return tuple(field for field in fields if model_has_field(self.model, field))

    def _build_fieldset_fields(self, fields):
        prepared_fields = []

        for item in fields:
            if isinstance(item, (tuple, list)):
                row = tuple(field for field in item if model_has_field(self.model, field))
                if row:
                    prepared_fields.append(row)
            else:
                if model_has_field(self.model, item):
                    prepared_fields.append(item)

        return tuple(prepared_fields)

    def get_list_display(self, request):
        fields = tuple(
            item for item in self.candidate_list_display
            if self._list_display_item_exists(item)
        )
        return fields or ("id", "__str__")

    def get_list_filter(self, request):
        return self._existing_fields(self.candidate_list_filter)

    def get_search_fields(self, request):
        return self._existing_fields(self.candidate_search_fields)

    def get_readonly_fields(self, request, obj=None):
        return self._existing_fields(self.readonly_candidate_fields)

    def get_autocomplete_fields(self, request):
        return self._existing_fields(self.autocomplete_candidate_fields)

    def get_list_select_related(self, request):
        return self._existing_fields(self.list_select_related_candidate)

    def get_ordering(self, request):
        result = []

        for item in self.ordering_candidate:
            raw_item = item.lstrip("-")
            if model_has_field(self.model, raw_item):
                result.append(item)

        return tuple(result) or ("id",)

    def get_fieldsets(self, request, obj=None):
        if not self.candidate_fieldsets:
            return super().get_fieldsets(request, obj)

        result = []

        for title, options in self.candidate_fieldsets:
            options_copy = dict(options)
            fields = self._build_fieldset_fields(options_copy.get("fields", ()))

            if fields:
                options_copy["fields"] = fields
                result.append((title, options_copy))

        return tuple(result) or super().get_fieldsets(request, obj)


class ActiveStateAdminMixin:
    """
    Массовые действия для моделей с полем is_active.
    """

    actions = ("make_active", "make_inactive")

    @admin.action(description="Сделать выбранные записи активными")
    def make_active(self, request, queryset):
        if not model_has_field(self.model, "is_active"):
            self.message_user(
                request,
                'У модели нет поля "is_active". Действие не выполнено.',
                level=messages.WARNING,
            )
            return

        updated = queryset.update(is_active=True)
        self.message_user(
            request,
            f"Активировано записей: {updated}.",
            level=messages.SUCCESS,
        )

    @admin.action(description="Сделать выбранные записи неактивными")
    def make_inactive(self, request, queryset):
        if not model_has_field(self.model, "is_active"):
            self.message_user(
                request,
                'У модели нет поля "is_active". Действие не выполнено.',
                level=messages.WARNING,
            )
            return

        updated = queryset.update(is_active=False)
        self.message_user(
            request,
            f"Деактивировано записей: {updated}.",
            level=messages.SUCCESS,
        )