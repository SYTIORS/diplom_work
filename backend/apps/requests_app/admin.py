from datetime import datetime

from django.contrib import admin, messages
from django.utils import timezone

from apps.common.admin import SafeModelAdminMixin, model_has_field
from . import models as request_models


Request = getattr(request_models, "Request", None)
RequestHistory = getattr(request_models, "RequestHistory", None)
RequestComment = getattr(request_models, "RequestComment", None)
RequestAttachment = getattr(request_models, "RequestAttachment", None)


def existing_model_fields(model, fields):
    return tuple(field for field in fields if model_has_field(model, field))


class RequestOverdueFilter(admin.SimpleListFilter):
    title = "Срок исполнения"
    parameter_name = "deadline_state"

    def lookups(self, request, model_admin):
        return (
            ("overdue", "Просроченные"),
            ("actual", "Не просроченные"),
            ("closed", "Закрытые"),
            ("without_deadline", "Без дедлайна"),
        )

    def queryset(self, request, queryset):
        model = queryset.model

        if not model_has_field(model, "deadline"):
            return queryset

        value = self.value()
        now_dt = timezone.now()
        now_date = timezone.localdate()

        closed_field_exists = model_has_field(model, "closed_at")

        if value == "overdue":
            qs = queryset.filter(deadline__isnull=False)
            if closed_field_exists:
                qs = qs.filter(closed_at__isnull=True)
            return qs.filter(deadline__lt=now_dt) | qs.filter(deadline__lt=now_date)

        if value == "actual":
            qs = queryset.filter(deadline__isnull=False)
            if closed_field_exists:
                qs = qs.filter(closed_at__isnull=True)
            return qs.filter(deadline__gte=now_dt) | qs.filter(deadline__gte=now_date)

        if value == "closed" and closed_field_exists:
            return queryset.filter(closed_at__isnull=False)

        if value == "without_deadline":
            return queryset.filter(deadline__isnull=True)

        return queryset


history_inlines = []
comment_inlines = []
attachment_inlines = []


if RequestHistory is not None:
    class RequestHistoryInline(admin.TabularInline):
        model = RequestHistory
        extra = 0
        show_change_link = True
        autocomplete_fields = existing_model_fields(
            RequestHistory,
            ("changed_by", "old_status", "new_status"),
        )
        readonly_fields = existing_model_fields(
            RequestHistory,
            ("changed_at",),
        )

    history_inlines = [RequestHistoryInline]


if RequestComment is not None:
    class RequestCommentInline(admin.TabularInline):
        model = RequestComment
        extra = 0
        show_change_link = True
        autocomplete_fields = existing_model_fields(
            RequestComment,
            ("author",),
        )
        readonly_fields = existing_model_fields(
            RequestComment,
            ("created_at",),
        )

    comment_inlines = [RequestCommentInline]


if RequestAttachment is not None:
    class RequestAttachmentInline(admin.TabularInline):
        model = RequestAttachment
        extra = 0
        show_change_link = True
        autocomplete_fields = existing_model_fields(
            RequestAttachment,
            ("uploaded_by",),
        )
        readonly_fields = existing_model_fields(
            RequestAttachment,
            ("uploaded_at",),
        )

    attachment_inlines = [RequestAttachmentInline]


if Request is not None:
    class RequestAdmin(SafeModelAdminMixin, admin.ModelAdmin):
        search_fields = existing_model_fields(
            Request,
            (
                "registration_number",
                "title",
                "description",
                "contractor__company_name",
                "contractor__contractor_code",
                "created_by__username",
                "assigned_to__username",
            ),
        )

        candidate_list_display = (
            "id",
            "registration_number",
            "title",
            "contractor",
            "category",
            "priority",
            "status",
            "created_by",
            "assigned_to",
            "deadline",
            "is_overdue_display",
            "created_at",
        )
        candidate_list_filter = (
            "status",
            "priority",
            "category",
            "created_at",
            "updated_at",
            "deadline",
            "closed_at",
        )
        candidate_search_fields = (
            "registration_number",
            "title",
            "description",
            "contractor__company_name",
            "contractor__contractor_code",
            "created_by__username",
            "assigned_to__username",
        )
        readonly_candidate_fields = (
            "registration_number",
            "created_at",
            "updated_at",
            "closed_at",
        )
        autocomplete_candidate_fields = (
            "contractor",
            "category",
            "priority",
            "status",
            "created_by",
            "assigned_to",
        )
        list_select_related_candidate = (
            "contractor",
            "category",
            "priority",
            "status",
            "created_by",
            "assigned_to",
        )
        ordering_candidate = (
            "-created_at",
        )
        candidate_fieldsets = (
            ("Основная информация", {
                "fields": (
                    "registration_number",
                    "title",
                    "description",
                )
            }),
            ("Классификация", {
                "fields": (
                    ("contractor", "category"),
                    ("priority", "status"),
                )
            }),
            ("Ответственные и сроки", {
                "fields": (
                    ("created_by", "assigned_to"),
                    ("deadline", "closed_at"),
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
        inlines = history_inlines + comment_inlines + attachment_inlines
        actions = ("assign_to_me", "clear_assigned_to")

        def get_list_filter(self, request):
            filters = list(super().get_list_filter(request))
            filters.append(RequestOverdueFilter)
            return tuple(filters)

        @admin.display(description="Просрочена", boolean=True)
        def is_overdue_display(self, obj):
            deadline = getattr(obj, "deadline", None)
            closed_at = getattr(obj, "closed_at", None)

            if not deadline or closed_at:
                return False

            if isinstance(deadline, datetime):
                return deadline < timezone.now()

            return deadline < timezone.localdate()

        @admin.action(description="Назначить меня исполнителем")
        def assign_to_me(self, request, queryset):
            if not model_has_field(self.model, "assigned_to"):
                self.message_user(
                    request,
                    'У модели нет поля "assigned_to".',
                    level=messages.WARNING,
                )
                return

            updated = queryset.update(assigned_to=request.user)
            self.message_user(
                request,
                f"Исполнитель назначен для записей: {updated}.",
                level=messages.SUCCESS,
            )

        @admin.action(description="Снять исполнителя")
        def clear_assigned_to(self, request, queryset):
            if not model_has_field(self.model, "assigned_to"):
                self.message_user(
                    request,
                    'У модели нет поля "assigned_to".',
                    level=messages.WARNING,
                )
                return

            updated = queryset.update(assigned_to=None)
            self.message_user(
                request,
                f"Исполнитель снят у записей: {updated}.",
                level=messages.SUCCESS,
            )

    admin.site.register(Request, RequestAdmin)


if RequestHistory is not None:
    class RequestHistoryAdmin(SafeModelAdminMixin, admin.ModelAdmin):
        search_fields = existing_model_fields(
            RequestHistory,
            (
                "request__registration_number",
                "request__title",
                "changed_by__username",
                "comment",
            ),
        )

        candidate_list_display = (
            "id",
            "request",
            "changed_by",
            "old_status",
            "new_status",
            "changed_at",
        )
        candidate_list_filter = (
            "old_status",
            "new_status",
            "changed_at",
        )
        candidate_search_fields = (
            "request__registration_number",
            "request__title",
            "changed_by__username",
            "comment",
        )
        readonly_candidate_fields = (
            "changed_at",
        )
        autocomplete_candidate_fields = (
            "request",
            "changed_by",
            "old_status",
            "new_status",
        )
        list_select_related_candidate = (
            "request",
            "changed_by",
            "old_status",
            "new_status",
        )
        ordering_candidate = (
            "-changed_at",
        )
        candidate_fieldsets = (
            ("Основная информация", {
                "fields": (
                    "request",
                    "changed_by",
                    ("old_status", "new_status"),
                    "comment",
                )
            }),
            ("Служебная информация", {
                "fields": (
                    "changed_at",
                )
            }),
        )
        date_hierarchy_candidate = "changed_at"

        list_per_page = 25
        save_on_top = True
        empty_value_display = "—"

    admin.site.register(RequestHistory, RequestHistoryAdmin)


if RequestComment is not None:
    class RequestCommentAdmin(SafeModelAdminMixin, admin.ModelAdmin):
        search_fields = existing_model_fields(
            RequestComment,
            (
                "request__registration_number",
                "request__title",
                "author__username",
                "text",
            ),
        )

        candidate_list_display = (
            "id",
            "request",
            "author",
            "short_text",
            "created_at",
        )
        candidate_list_filter = (
            "created_at",
        )
        candidate_search_fields = (
            "request__registration_number",
            "request__title",
            "author__username",
            "text",
        )
        readonly_candidate_fields = (
            "created_at",
        )
        autocomplete_candidate_fields = (
            "request",
            "author",
        )
        list_select_related_candidate = (
            "request",
            "author",
        )
        ordering_candidate = (
            "-created_at",
        )
        candidate_fieldsets = (
            ("Основная информация", {
                "fields": (
                    "request",
                    "author",
                    "text",
                )
            }),
            ("Служебная информация", {
                "fields": (
                    "created_at",
                )
            }),
        )
        date_hierarchy_candidate = "created_at"

        list_per_page = 25
        save_on_top = True
        empty_value_display = "—"

        @admin.display(description="Комментарий")
        def short_text(self, obj):
            text = getattr(obj, "text", "") or ""
            return text[:60] + "..." if len(text) > 60 else text

    admin.site.register(RequestComment, RequestCommentAdmin)


if RequestAttachment is not None:
    class RequestAttachmentAdmin(SafeModelAdminMixin, admin.ModelAdmin):
        search_fields = existing_model_fields(
            RequestAttachment,
            (
                "request__registration_number",
                "request__title",
                "uploaded_by__username",
                "file",
            ),
        )

        candidate_list_display = (
            "id",
            "request",
            "file",
            "uploaded_by",
            "uploaded_at",
        )
        candidate_list_filter = (
            "uploaded_at",
        )
        candidate_search_fields = (
            "request__registration_number",
            "request__title",
            "uploaded_by__username",
            "file",
        )
        readonly_candidate_fields = (
            "uploaded_at",
        )
        autocomplete_candidate_fields = (
            "request",
            "uploaded_by",
        )
        list_select_related_candidate = (
            "request",
            "uploaded_by",
        )
        ordering_candidate = (
            "-uploaded_at",
        )
        candidate_fieldsets = (
            ("Основная информация", {
                "fields": (
                    "request",
                    "file",
                    "uploaded_by",
                )
            }),
            ("Служебная информация", {
                "fields": (
                    "uploaded_at",
                )
            }),
        )
        date_hierarchy_candidate = "uploaded_at"

        list_per_page = 25
        save_on_top = True
        empty_value_display = "—"

    admin.site.register(RequestAttachment, RequestAttachmentAdmin)