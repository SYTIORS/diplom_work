from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UserPassesTestMixin,
)
from django.db.models import Q


class PageTitleMixin:
    page_title = None

    def get_page_title(self):
        return self.page_title

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = self.get_page_title()
        return context


class SearchAndActiveFilterMixin:
    search_param = "q"
    active_param = "is_active"
    search_fields = ()
    active_filter_enabled = True

    def get_search_query(self):
        return self.request.GET.get(self.search_param, "").strip()

    def get_active_filter_value(self):
        return self.request.GET.get(self.active_param, "all").strip()

    def apply_search(self, queryset):
        query = self.get_search_query()
        if not query or not self.search_fields:
            return queryset

        conditions = Q()
        for field_name in self.search_fields:
            conditions |= Q(**{f"{field_name}__icontains": query})

        return queryset.filter(conditions)

    def apply_active_filter(self, queryset):
        if not self.active_filter_enabled:
            return queryset

        filter_value = self.get_active_filter_value()

        if filter_value == "active":
            return queryset.filter(is_active=True)
        if filter_value == "inactive":
            return queryset.filter(is_active=False)

        return queryset

    def get_queryset(self):
        queryset = super().get_queryset()
        queryset = self.apply_search(queryset)
        queryset = self.apply_active_filter(queryset)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["current_q"] = self.get_search_query()
        context["current_is_active"] = self.get_active_filter_value()
        return context


class AdminOrManagerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """
    Даёт доступ:
    - суперпользователю
    - staff-пользователю
    - пользователю из групп admin / manager
    - пользователю, у которого profile.role.name / code / title == admin или manager
    """

    permission_denied_message = "У вас нет доступа к этому разделу."

    def test_func(self):
        user = self.request.user

        if not user.is_authenticated:
            return False

        if user.is_superuser or user.is_staff:
            return True

        group_names = {group.name.lower() for group in user.groups.all()}
        allowed_groups = {"admin", "manager", "администратор", "менеджер"}

        if group_names & allowed_groups:
            return True

        profile = getattr(user, "profile", None)
        if not profile:
            return False

        role = getattr(profile, "role", None)
        if not role:
            return False

        possible_values = set()

        for attr_name in ("name", "code", "title"):
            value = getattr(role, attr_name, None)
            if value:
                possible_values.add(str(value).strip().lower())

        allowed_roles = {"admin", "manager", "администратор", "менеджер"}
        return bool(possible_values & allowed_roles)