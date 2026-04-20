from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from django.utils import timezone
from .forms import RequestFilterForm


from apps.common.mixins import PageTitleMixin
from apps.contractors.models import Contractor
from apps.references.models import RequestCategory, RequestPriority, RequestStatus
from apps.requests_app.forms import (
    RequestAssignForm,
    RequestCommentForm,
    RequestForm,
    RequestStatusChangeForm,
)
from apps.requests_app.models import Request, RequestComment, RequestHistory

User = get_user_model()


def generate_registration_number():
    while True:
        value = timezone.now().strftime("REQ-%Y%m%d-%H%M%S-%f")
        if not Request.objects.filter(registration_number=value).exists():
            return value


def is_closed_status(status_obj):
    if not status_obj:
        return False

    value = str(status_obj.name).strip().lower()
    closed_names = {
        "закрыта",
        "закрыто",
        "закрыт",
        "выполнена",
        "выполнено",
        "выполнен",
        "завершена",
        "завершено",
        "решена",
        "resolved",
        "closed",
        "done",
        "completed",
    }
    return value in closed_names


class RequestListView(LoginRequiredMixin, ListView):
    model = Request
    template_name = "requests_app/request_list.html"
    context_object_name = "requests"
    paginate_by = 10

    SORT_MAP = {
        "registration_number": "registration_number",
        "-registration_number": "-registration_number",
        "title": "title",
        "-title": "-title",
        "contractor": "contractor__company_name",
        "-contractor": "-contractor__company_name",
        "status": "status__name",
        "-status": "-status__name",
        "priority": "priority__name",
        "-priority": "-priority__name",
        "deadline": "deadline",
        "-deadline": "-deadline",
        "created_at": "created_at",
        "-created_at": "-created_at",
    }

    def get_filter_form(self):
        if not hasattr(self, "_filter_form"):
            self._filter_form = RequestFilterForm(self.request.GET or None)
        return self._filter_form

    def get_quick_filter(self):
        return self.request.GET.get("quick", "").strip()

    def get_sort(self):
        sort_value = self.request.GET.get("sort", "-created_at").strip()
        if sort_value in self.SORT_MAP:
            return sort_value
        return "-created_at"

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
        queryset = (
            Request.objects.select_related(
                "contractor",
                "category",
                "priority",
                "status",
                "created_by",
                "assigned_to",
            )
            .all()
        )

        form = self.get_filter_form()

        if form.is_valid():
            q = form.cleaned_data.get("q")
            status = form.cleaned_data.get("status")
            priority = form.cleaned_data.get("priority")
            contractor = form.cleaned_data.get("contractor")
            date_from = form.cleaned_data.get("date_from")
            date_to = form.cleaned_data.get("date_to")

            if q:
                queryset = queryset.filter(
                    Q(registration_number__icontains=q)
                    | Q(title__icontains=q)
                    | Q(description__icontains=q)
                    | Q(contractor__company_name__icontains=q)
                )

            if status:
                queryset = queryset.filter(status=status)

            if priority:
                queryset = queryset.filter(priority=priority)

            if contractor:
                queryset = queryset.filter(contractor=contractor)

            if date_from:
                queryset = queryset.filter(created_at__date__gte=date_from)

            if date_to:
                queryset = queryset.filter(created_at__date__lte=date_to)

        quick = self.get_quick_filter()
        now = timezone.now()

        if quick == "mine":
            queryset = queryset.filter(created_by=self.request.user)

        elif quick == "assigned_to_me":
            queryset = queryset.filter(assigned_to=self.request.user)

        elif quick == "overdue":
            queryset = queryset.filter(deadline__lt=now, closed_at__isnull=True)

        elif quick == "unassigned":
            queryset = queryset.filter(assigned_to__isnull=True)

        elif quick == "new":
            queryset = queryset.filter(
                Q(status__name__iexact="Новая")
                | Q(status__name__iexact="Новый")
                | Q(status__name__iexact="New")
            )

        elif quick == "closed":
            queryset = queryset.filter(
                Q(closed_at__isnull=False)
                | Q(status__name__iexact="Закрыта")
                | Q(status__name__iexact="Закрыт")
                | Q(status__name__iexact="Closed")
            )

        ordering = self.SORT_MAP[self.get_sort()]
        return queryset.order_by(ordering, "-id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        params = self.request.GET.copy()
        if "page" in params:
            del params["page"]

        context["filter_form"] = self.get_filter_form()
        context["current_quick"] = self.get_quick_filter()
        context["current_sort"] = self.get_sort()
        context["query_string"] = params.urlencode()

        context["quick_filter_urls"] = {
            "all": self.build_url(quick=""),
            "mine": self.build_url(quick="mine"),
            "assigned_to_me": self.build_url(quick="assigned_to_me"),
            "overdue": self.build_url(quick="overdue"),
            "unassigned": self.build_url(quick="unassigned"),
            "new": self.build_url(quick="new"),
            "closed": self.build_url(quick="closed"),
        }

        context["sort_urls"] = {
            "registration_number": self.build_url(sort=self.get_toggle_sort("registration_number")),
            "title": self.build_url(sort=self.get_toggle_sort("title")),
            "contractor": self.build_url(sort=self.get_toggle_sort("contractor")),
            "status": self.build_url(sort=self.get_toggle_sort("status")),
            "priority": self.build_url(sort=self.get_toggle_sort("priority")),
            "deadline": self.build_url(sort=self.get_toggle_sort("deadline")),
            "created_at": self.build_url(sort=self.get_toggle_sort("created_at")),
        }

        context["sort_indicators"] = {
            "registration_number": self.get_sort_indicator("registration_number"),
            "title": self.get_sort_indicator("title"),
            "contractor": self.get_sort_indicator("contractor"),
            "status": self.get_sort_indicator("status"),
            "priority": self.get_sort_indicator("priority"),
            "deadline": self.get_sort_indicator("deadline"),
            "created_at": self.get_sort_indicator("created_at"),
        }

        return context
    
class RequestDetailView(LoginRequiredMixin, PageTitleMixin, DetailView):
    model = Request
    template_name = "requests_app/request_detail.html"
    context_object_name = "request_obj"
    page_title = "Карточка заявки"

    def get_queryset(self):
        return Request.objects.select_related(
            "contractor",
            "category",
            "priority",
            "status",
            "created_by",
            "assigned_to",
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        request_obj = self.object

        context["comments"] = (
            RequestComment.objects.filter(request=request_obj)
            .select_related("author")
            .order_by("-created_at")
        )
        context["history"] = (
            RequestHistory.objects.filter(request=request_obj)
            .select_related("changed_by", "old_status", "new_status")
            .order_by("-changed_at")
        )

        context["status_form"] = RequestStatusChangeForm()
        context["assign_form"] = RequestAssignForm(
            initial={"assigned_to": request_obj.assigned_to}
        )
        context["comment_form"] = RequestCommentForm()
        return context


class RequestCreateView(
    PermissionRequiredMixin,
    SuccessMessageMixin,
    PageTitleMixin,
    CreateView,
):
    model = Request
    form_class = RequestForm
    template_name = "requests_app/request_form.html"
    permission_required = "requests_app.add_request"
    page_title = "Создание заявки"
    success_message = "Заявка успешно создана."

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save(commit=False)
            self.object.created_by = self.request.user

            if not self.object.registration_number:
                self.object.registration_number = generate_registration_number()

            if self.object.status and is_closed_status(self.object.status):
                self.object.closed_at = timezone.now()

            self.object.save()

            RequestHistory.objects.create(
                request=self.object,
                changed_by=self.request.user,
                old_status=None,
                new_status=self.object.status,
                comment="Заявка создана.",
            )

        messages.success(self.request, self.success_message)
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("requests_app:detail", kwargs={"pk": self.object.pk})


class RequestUpdateView(
    PermissionRequiredMixin,
    PageTitleMixin,
    UpdateView,
):
    model = Request
    form_class = RequestForm
    template_name = "requests_app/request_form.html"
    permission_required = "requests_app.change_request"
    page_title = "Редактирование заявки"

    def form_valid(self, form):
        old_object = Request.objects.select_related(
            "contractor",
            "category",
            "priority",
            "status",
            "assigned_to",
        ).get(pk=self.object.pk)

        with transaction.atomic():
            self.object = form.save(commit=False)

            changed_fields = []

            if old_object.contractor_id != self.object.contractor_id:
                changed_fields.append("контрагент")
            if old_object.category_id != self.object.category_id:
                changed_fields.append("категория")
            if old_object.priority_id != self.object.priority_id:
                changed_fields.append("приоритет")
            if old_object.status_id != self.object.status_id:
                changed_fields.append("статус")
            if old_object.title != self.object.title:
                changed_fields.append("заголовок")
            if old_object.description != self.object.description:
                changed_fields.append("описание")
            if old_object.assigned_to_id != self.object.assigned_to_id:
                changed_fields.append("исполнитель")
            if old_object.deadline != self.object.deadline:
                changed_fields.append("срок исполнения")

            if self.object.status and is_closed_status(self.object.status):
                self.object.closed_at = self.object.closed_at or timezone.now()
            elif old_object.status_id != self.object.status_id:
                self.object.closed_at = None

            self.object.save()

            if changed_fields:
                comment = "Изменены поля: " + ", ".join(changed_fields) + "."
                RequestHistory.objects.create(
                    request=self.object,
                    changed_by=self.request.user,
                    old_status=old_object.status,
                    new_status=self.object.status,
                    comment=comment,
                )

        messages.success(self.request, "Заявка успешно обновлена.")
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("requests_app:detail", kwargs={"pk": self.object.pk})


class RequestChangeStatusView(PermissionRequiredMixin, View):
    permission_required = "requests_app.change_request"

    def post(self, request, pk):
        request_obj = get_object_or_404(Request, pk=pk)
        form = RequestStatusChangeForm(request.POST)

        if not form.is_valid():
            messages.error(request, "Ошибка при изменении статуса.")
            return redirect("requests_app:detail", pk=pk)

        old_status = request_obj.status
        new_status = form.cleaned_data["status"]
        comment = form.cleaned_data["comment"].strip()

        with transaction.atomic():
            request_obj.status = new_status

            if is_closed_status(new_status):
                request_obj.closed_at = timezone.now()
            else:
                request_obj.closed_at = None

            request_obj.save(update_fields=["status", "closed_at", "updated_at"])

            history_comment = comment or "Статус заявки изменён."
            RequestHistory.objects.create(
                request=request_obj,
                changed_by=request.user,
                old_status=old_status,
                new_status=new_status,
                comment=history_comment,
            )

        messages.success(request, "Статус заявки успешно изменён.")
        return redirect("requests_app:detail", pk=pk)


class RequestAssignView(PermissionRequiredMixin, View):
    permission_required = "requests_app.change_request"

    def post(self, request, pk):
        request_obj = get_object_or_404(Request, pk=pk)
        form = RequestAssignForm(request.POST)

        if not form.is_valid():
            messages.error(request, "Ошибка при назначении исполнителя.")
            return redirect("requests_app:detail", pk=pk)

        assigned_to = form.cleaned_data["assigned_to"]
        comment = form.cleaned_data["comment"].strip()

        with transaction.atomic():
            request_obj.assigned_to = assigned_to
            request_obj.save(update_fields=["assigned_to", "updated_at"])

            if assigned_to:
                auto_comment = f"Назначен исполнитель: {assigned_to}."
            else:
                auto_comment = "Исполнитель снят с заявки."

            final_comment = auto_comment
            if comment:
                final_comment = f"{auto_comment} {comment}"

            RequestHistory.objects.create(
                request=request_obj,
                changed_by=request.user,
                old_status=request_obj.status,
                new_status=request_obj.status,
                comment=final_comment,
            )

        messages.success(request, "Исполнитель успешно обновлён.")
        return redirect("requests_app:detail", pk=pk)


class RequestAddCommentView(PermissionRequiredMixin, View):
    permission_required = "requests_app.add_requestcomment"

    def post(self, request, pk):
        request_obj = get_object_or_404(Request, pk=pk)
        form = RequestCommentForm(request.POST)

        if not form.is_valid():
            messages.error(request, "Комментарий не был сохранён.")
            return redirect("requests_app:detail", pk=pk)

        with transaction.atomic():
            comment_obj = form.save(commit=False)
            comment_obj.request = request_obj
            comment_obj.author = request.user
            comment_obj.save()

            RequestHistory.objects.create(
                request=request_obj,
                changed_by=request.user,
                old_status=request_obj.status,
                new_status=request_obj.status,
                comment=f"Добавлен комментарий: {comment_obj.text}",
            )

        messages.success(request, "Комментарий добавлен.")
        return redirect("requests_app:detail", pk=pk)