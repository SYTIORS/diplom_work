from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse
from django.views.generic import CreateView, ListView, UpdateView

from apps.common.mixins import PageTitleMixin, SearchAndActiveFilterMixin
from apps.references.forms import (
    RequestCategoryForm,
    RequestPriorityForm,
    RequestStatusForm,
)
from apps.references.models import RequestCategory, RequestPriority, RequestStatus


class BaseReferenceListView(
    LoginRequiredMixin,
    PageTitleMixin,
    SearchAndActiveFilterMixin,
    ListView,
):
    template_name = "references/reference_list.html"
    context_object_name = "items"
    paginate_by = 10
    search_fields = ("name", "description")
    create_url_name = ""
    edit_url_name = ""
    section_title = ""

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.order_by("sort_order", "name")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["create_url_name"] = self.create_url_name
        context["edit_url_name"] = self.edit_url_name
        context["section_title"] = self.section_title
        return context


class BaseReferenceCreateView(
    PermissionRequiredMixin,
    SuccessMessageMixin,
    PageTitleMixin,
    CreateView,
):
    template_name = "references/reference_form.html"
    success_message = "Запись успешно создана."
    cancel_url_name = ""

    def get_permission_required(self):
        return (f"{self.model._meta.app_label}.add_{self.model._meta.model_name}",)

    def get_success_url(self):
        return reverse(self.cancel_url_name)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cancel_url_name"] = self.cancel_url_name
        return context


class BaseReferenceUpdateView(
    PermissionRequiredMixin,
    SuccessMessageMixin,
    PageTitleMixin,
    UpdateView,
):
    template_name = "references/reference_form.html"
    success_message = "Запись успешно обновлена."
    cancel_url_name = ""

    def get_permission_required(self):
        return (f"{self.model._meta.app_label}.change_{self.model._meta.model_name}",)

    def get_success_url(self):
        return reverse(self.cancel_url_name)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cancel_url_name"] = self.cancel_url_name
        return context


class RequestCategoryListView(BaseReferenceListView):
    model = RequestCategory
    page_title = "Категории заявок"
    section_title = "Категории заявок"
    create_url_name = "references:category_create"
    edit_url_name = "references:category_edit"


class RequestCategoryCreateView(BaseReferenceCreateView):
    model = RequestCategory
    form_class = RequestCategoryForm
    page_title = "Создание категории"
    cancel_url_name = "references:category_list"


class RequestCategoryUpdateView(BaseReferenceUpdateView):
    model = RequestCategory
    form_class = RequestCategoryForm
    page_title = "Редактирование категории"
    cancel_url_name = "references:category_list"


class RequestPriorityListView(BaseReferenceListView):
    model = RequestPriority
    page_title = "Приоритеты заявок"
    section_title = "Приоритеты заявок"
    create_url_name = "references:priority_create"
    edit_url_name = "references:priority_edit"


class RequestPriorityCreateView(BaseReferenceCreateView):
    model = RequestPriority
    form_class = RequestPriorityForm
    page_title = "Создание приоритета"
    cancel_url_name = "references:priority_list"


class RequestPriorityUpdateView(BaseReferenceUpdateView):
    model = RequestPriority
    form_class = RequestPriorityForm
    page_title = "Редактирование приоритета"
    cancel_url_name = "references:priority_list"


class RequestStatusListView(BaseReferenceListView):
    model = RequestStatus
    page_title = "Статусы заявок"
    section_title = "Статусы заявок"
    create_url_name = "references:status_create"
    edit_url_name = "references:status_edit"


class RequestStatusCreateView(BaseReferenceCreateView):
    model = RequestStatus
    form_class = RequestStatusForm
    page_title = "Создание статуса"
    cancel_url_name = "references:status_list"


class RequestStatusUpdateView(BaseReferenceUpdateView):
    model = RequestStatus
    form_class = RequestStatusForm
    page_title = "Редактирование статуса"
    cancel_url_name = "references:status_list"