from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from django.db.models import Q

from .forms import ContractorFilterForm
from .models import Contractor
from apps.common.mixins import PageTitleMixin, SearchAndActiveFilterMixin
from apps.contractors.forms import ContractorForm
from apps.contractors.models import Contractor


class ContractorListView(LoginRequiredMixin, ListView):
    model = Contractor
    template_name = "contractors/contractor_list.html"
    context_object_name = "contractors"
    paginate_by = 10

    SORT_MAP = {
        "company_name": "company_name",
        "-company_name": "-company_name",
        "contractor_code": "contractor_code",
        "-contractor_code": "-contractor_code",
        "tax_number": "tax_number",
        "-tax_number": "-tax_number",
        "email": "email",
        "-email": "-email",
        "phone": "phone",
        "-phone": "-phone",
        "contact_person": "contact_person",
        "-contact_person": "-contact_person",
        "is_active": "is_active",
        "-is_active": "-is_active",
        "created_at": "created_at",
        "-created_at": "-created_at",
    }

    def get_filter_form(self):
        if not hasattr(self, "_filter_form"):
            self._filter_form = ContractorFilterForm(self.request.GET or None)
        return self._filter_form

    def get_sort(self):
        sort_value = self.request.GET.get("sort", "company_name").strip()
        if sort_value in self.SORT_MAP:
            return sort_value
        return "company_name"

    def build_url(self, **updates):
        params = self.request.GET.copy()

        if "page" in params:
            del params["page"]

        for key, value in updates.items():
            if value in (None, ""):
                if key in params:
                    del params[key]
            else:
                params[key] = str(value)

        query_string = params.urlencode()
        if query_string:
            return f"{self.request.path}?{query_string}"
        return self.request.path

    def get_toggle_sort(self, field_name):
        current_sort = self.get_sort()
        if current_sort == field_name:
            return f"-{field_name}"
        return field_name

    def get_sort_indicator(self, field_name):
        current_sort = self.get_sort()
        if current_sort == field_name:
            return "↑"
        if current_sort == f"-{field_name}":
            return "↓"
        return ""

    def get_queryset(self):
        queryset = Contractor.objects.all()

        form = self.get_filter_form()

        if form.is_valid():
            q = form.cleaned_data.get("q")
            is_active = form.cleaned_data.get("is_active")
            date_from = form.cleaned_data.get("date_from")
            date_to = form.cleaned_data.get("date_to")

            if q:
                queryset = queryset.filter(
                    Q(company_name__icontains=q)
                    | Q(contractor_code__icontains=q)
                    | Q(tax_number__icontains=q)
                    | Q(email__icontains=q)
                    | Q(phone__icontains=q)
                    | Q(contact_person__icontains=q)
                )

            if is_active == "1":
                queryset = queryset.filter(is_active=True)
            elif is_active == "0":
                queryset = queryset.filter(is_active=False)

            if date_from:
                queryset = queryset.filter(created_at__date__gte=date_from)

            if date_to:
                queryset = queryset.filter(created_at__date__lte=date_to)

        ordering = self.SORT_MAP[self.get_sort()]
        return queryset.order_by(ordering, "id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        params = self.request.GET.copy()
        if "page" in params:
            del params["page"]

        context["filter_form"] = self.get_filter_form()
        context["current_sort"] = self.get_sort()
        context["query_string"] = params.urlencode()

        context["sort_urls"] = {
            "company_name": self.build_url(sort=self.get_toggle_sort("company_name")),
            "contractor_code": self.build_url(sort=self.get_toggle_sort("contractor_code")),
            "tax_number": self.build_url(sort=self.get_toggle_sort("tax_number")),
            "email": self.build_url(sort=self.get_toggle_sort("email")),
            "phone": self.build_url(sort=self.get_toggle_sort("phone")),
            "contact_person": self.build_url(sort=self.get_toggle_sort("contact_person")),
            "is_active": self.build_url(sort=self.get_toggle_sort("is_active")),
            "created_at": self.build_url(sort=self.get_toggle_sort("created_at")),
        }

        context["sort_indicators"] = {
            "company_name": self.get_sort_indicator("company_name"),
            "contractor_code": self.get_sort_indicator("contractor_code"),
            "tax_number": self.get_sort_indicator("tax_number"),
            "email": self.get_sort_indicator("email"),
            "phone": self.get_sort_indicator("phone"),
            "contact_person": self.get_sort_indicator("contact_person"),
            "is_active": self.get_sort_indicator("is_active"),
            "created_at": self.get_sort_indicator("created_at"),
        }

        return context

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.get_filter_form()

        params = self.request.GET.copy()
        if "page" in params:
            del params["page"]

        context["query_string"] = params.urlencode()
        return context


class ContractorDetailView(LoginRequiredMixin, PageTitleMixin, DetailView):
    model = Contractor
    template_name = "contractors/contractor_detail.html"
    context_object_name = "contractor"
    page_title = "Карточка контрагента"


class ContractorCreateView(
    PermissionRequiredMixin,
    SuccessMessageMixin,
    PageTitleMixin,
    CreateView,
):
    model = Contractor
    form_class = ContractorForm
    template_name = "contractors/contractor_form.html"
    permission_required = "contractors.add_contractor"
    page_title = "Создание контрагента"
    success_message = "Контрагент успешно создан."

    def get_success_url(self):
        return reverse("contractors:detail", kwargs={"pk": self.object.pk})


class ContractorUpdateView(
    PermissionRequiredMixin,
    SuccessMessageMixin,
    PageTitleMixin,
    UpdateView,
):
    model = Contractor
    form_class = ContractorForm
    template_name = "contractors/contractor_form.html"
    permission_required = "contractors.change_contractor"
    page_title = "Редактирование контрагента"
    success_message = "Контрагент успешно обновлён."

    def get_success_url(self):
        return reverse("contractors:detail", kwargs={"pk": self.object.pk})


class ContractorToggleActivityView(PermissionRequiredMixin, View):
    permission_required = "contractors.change_contractor"

    def post(self, request, pk):
        contractor = get_object_or_404(Contractor, pk=pk)
        contractor.is_active = not contractor.is_active
        contractor.save(update_fields=["is_active"])

        if contractor.is_active:
            messages.success(request, "Контрагент активирован.")
        else:
            messages.warning(request, "Контрагент деактивирован.")

        return redirect("contractors:detail", pk=contractor.pk)