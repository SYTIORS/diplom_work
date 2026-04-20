from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.admin.sites import NotRegistered

from apps.common.admin import ActiveStateAdminMixin, SafeModelAdminMixin, model_has_field
from . import models as accounts_models


User = get_user_model()
Profile = getattr(accounts_models, "Profile", None)
Role = getattr(accounts_models, "Role", None)


def existing_model_fields(model, fields):
    return tuple(field for field in fields if model_has_field(model, field))


if Profile is not None:
    class ProfileInline(admin.StackedInline):
        model = Profile
        extra = 0
        can_delete = False
        verbose_name_plural = "Профиль"
        autocomplete_fields = existing_model_fields(Profile, ("role",))
        readonly_fields = existing_model_fields(Profile, ("created_at", "updated_at"))


class UserAdmin(DjangoUserAdmin):
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "is_staff",
        "is_active",
        "is_superuser",
    )
    list_filter = (
        "is_staff",
        "is_active",
        "is_superuser",
        "groups",
    )
    search_fields = (
        "username",
        "first_name",
        "last_name",
        "email",
    )
    ordering = ("username",)

    if Profile is not None:
        inlines = [ProfileInline]


try:
    admin.site.unregister(User)
except NotRegistered:
    pass

admin.site.register(User, UserAdmin)


if Role is not None:
    class RoleAdmin(ActiveStateAdminMixin, SafeModelAdminMixin, admin.ModelAdmin):
        search_fields = existing_model_fields(
            Role,
            ("name", "code", "description"),
        )

        candidate_list_display = (
            "id",
            "name",
            "code",
            "description",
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
                    "is_active",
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

    admin.site.register(Role, RoleAdmin)


if Profile is not None:
    class ProfileAdmin(ActiveStateAdminMixin, SafeModelAdminMixin, admin.ModelAdmin):
        search_fields = existing_model_fields(
            Profile,
            (
                "user__username",
                "user__first_name",
                "user__last_name",
                "user__email",
                "phone",
                "department",
            ),
        )

        candidate_list_display = (
            "id",
            "user",
            "role",
            "phone",
            "department",
            "is_active",
            "created_at",
        )
        candidate_list_filter = (
            "role",
            "is_active",
            "created_at",
        )
        candidate_search_fields = (
            "user__username",
            "user__first_name",
            "user__last_name",
            "user__email",
            "phone",
            "department",
        )
        readonly_candidate_fields = (
            "created_at",
            "updated_at",
        )
        autocomplete_candidate_fields = (
            "user",
            "role",
        )
        list_select_related_candidate = (
            "user",
            "role",
        )
        ordering_candidate = (
            "-created_at",
        )
        candidate_fieldsets = (
            ("Основная информация", {
                "fields": (
                    ("user", "role"),
                    ("phone", "department"),
                    "is_active",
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

    admin.site.register(Profile, ProfileAdmin)