from django.contrib import admin

from apps.common.admin import ActiveStateAdminMixin, SafeModelAdminMixin, model_has_field
from .models import RequestCategory, RequestPriority, RequestStatus


def existing_model_fields(model, fields):
    return tuple(field for field in fields if model_has_field(model, field))


@admin.register(RequestCategory)
class RequestCategoryAdmin(ActiveStateAdminMixin, SafeModelAdminMixin, admin.ModelAdmin):
    search_fields = existing_model_fields(
        RequestCategory,
        ("name", "code", "description"),
    )

    candidate_list_display = (
        "id",
        "name",
        "code",
        "is_active",
        "created_at",
    )
    candidate_list_filter = (
        "is_active",
        "created_at",
    )
    candidate_search_fields = (
        "name",
        "code",
        "description",
    )
    readonly_candidate_fields = (
        "created_at",
        "updated_at",
    )
    ordering_candidate = (
        "name",
    )
    candidate_fieldsets = (
        ("Основная информация", {
            "fields": (
                ("name", "code"),
                "description",
            )
        }),
        ("Служебная информация", {
            "fields": (
                "is_active",
                ("created_at", "updated_at"),
            )
        }),
    )
    date_hierarchy_candidate = "created_at"

    list_per_page = 25
    save_on_top = True
    empty_value_display = "—"


@admin.register(RequestPriority)
class RequestPriorityAdmin(ActiveStateAdminMixin, SafeModelAdminMixin, admin.ModelAdmin):
    search_fields = existing_model_fields(
        RequestPriority,
        ("name", "code", "description"),
    )

    candidate_list_display = (
        "id",
        "name",
        "code",
        "level",
        "is_active",
        "created_at",
    )
    candidate_list_filter = (
        "is_active",
        "created_at",
    )
    candidate_search_fields = (
        "name",
        "code",
        "description",
    )
    readonly_candidate_fields = (
        "created_at",
        "updated_at",
    )
    ordering_candidate = (
        "level",
        "name",
    )
    candidate_fieldsets = (
        ("Основная информация", {
            "fields": (
                ("name", "code"),
                ("level", "is_active"),
                "description",
            )
        }),
        ("Служебная информация", {
            "fields": (
                ("created_at", "updated_at"),
            )
        }),
    )
    date_hierarchy_candidate = "created_at"

    list_per_page = 25
    save_on_top = True
    empty_value_display = "—"


@admin.register(RequestStatus)
class RequestStatusAdmin(ActiveStateAdminMixin, SafeModelAdminMixin, admin.ModelAdmin):
    search_fields = existing_model_fields(
        RequestStatus,
        ("name", "code", "description"),
    )

    candidate_list_display = (
        "id",
        "name",
        "code",
        "is_final",
        "is_active",
        "created_at",
    )
    candidate_list_filter = (
        "is_final",
        "is_active",
        "created_at",
    )
    candidate_search_fields = (
        "name",
        "code",
        "description",
    )
    readonly_candidate_fields = (
        "created_at",
        "updated_at",
    )
    ordering_candidate = (
        "name",
    )
    candidate_fieldsets = (
        ("Основная информация", {
            "fields": (
                ("name", "code"),
                ("is_final", "is_active"),
                "description",
            )
        }),
        ("Служебная информация", {
            "fields": (
                ("created_at", "updated_at"),
            )
        }),
    )
    date_hierarchy_candidate = "created_at"

    list_per_page = 25
    save_on_top = True
    empty_value_display = "—"