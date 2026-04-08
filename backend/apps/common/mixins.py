from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied


class TitleMixin:
    page_title = ""

    def get_page_title(self):
        return self.page_title

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = self.get_page_title()
        return context


class StaffRequiredMixin(LoginRequiredMixin):
    """
    Миксин для ограничения доступа только сотрудникам.
    При необходимости позже заменим на более точную ролевую модель.
    """

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        if not request.user.is_staff and not request.user.is_superuser:
            raise PermissionDenied("У вас нет прав доступа к этой странице.")

        return super().dispatch(request, *args, **kwargs)