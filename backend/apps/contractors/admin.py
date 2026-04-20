from django.contrib import admin

from apps.common.admin import ActiveStateAdminMixin, SafeModelAdminMixin, model_has_field
from .models import Contractor


def existing_model_fields(model, fields):
    return tuple(field for field in fields if model_has_field(model, field))


@admin.register(Contractor)
class ContractorAdmin(ActiveStateAdminMixin, SafeModelAdminMixin, admin.ModelAdmin):
    search_fields = existing_model_fields(
        Contractor,
        (
            "company_name",
            "contractor_code",
            "tax_number",
            "phone",
            "email",
            "contact_person",
            "address",
        ),
    )

    candidate_list_display = (
        "id",
        "company_name",
        "contractor_code",
        "tax_number",
        "contact_person",
        "phone",
        "email",
        "is_active",
        "created_at",
    )
    candidate_list_filter = (
        "is_active",
        "created_at",
    )
    candidate_search_fields = (
        "company_name",
        "contractor_code",
        "tax_number",
        "phone",
        "email",
        "contact_person",
        "address",
    )
    readonly_candidate_fields = (
        "created_at",
        "updated_at",
    )
    ordering_candidate = (
        "company_name",
    )
    candidate_fieldsets = (
        ("Основная информация", {
            "fields": (
                ("company_name", "contractor_code"),
                ("tax_number", "is_active"),
            )
        }),
        ("Контакты", {
            "fields": (
                "contact_person",
                ("phone", "email"),
                "address",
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