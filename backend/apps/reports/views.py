from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.utils import timezone
from django.views.generic import TemplateView

from apps.common.mixins import PageTitleMixin
from apps.requests_app.models import Request
from apps.reports.forms import ReportFilterForm


class ReportListView(LoginRequiredMixin, PageTitleMixin, TemplateView):
    template_name = "reports/report_list.html"
    page_title = "Отчёты по заявкам"

    def get_base_queryset(self):
        return Request.objects.select_related(
            "contractor",
            "status",
            "priority",
            "assigned_to",
            "created_by",
        )

    def apply_filters(self, queryset, cleaned_data):
        q = cleaned_data.get("q")
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")
        status = cleaned_data.get("status")
        priority = cleaned_data.get("priority")
        contractor = cleaned_data.get("contractor")
        assigned_to = cleaned_data.get("assigned_to")
        only_overdue = cleaned_data.get("only_overdue")
        only_closed = cleaned_data.get("only_closed")

        if q:
            queryset = queryset.filter(
                Q(registration_number__icontains=q)
                | Q(title__icontains=q)
                | Q(description__icontains=q)
                | Q(contractor__company_name__icontains=q)
                | Q(status__name__icontains=q)
                | Q(priority__name__icontains=q)
            )

        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)

        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)

        if status:
            queryset = queryset.filter(status=status)

        if priority:
            queryset = queryset.filter(priority=priority)

        if contractor:
            queryset = queryset.filter(contractor=contractor)

        if assigned_to:
            queryset = queryset.filter(assigned_to=assigned_to)

        if only_overdue:
            queryset = queryset.filter(deadline__lt=timezone.now(), closed_at__isnull=True)

        if only_closed:
            queryset = queryset.filter(closed_at__isnull=False)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        form = ReportFilterForm(self.request.GET or None)
        queryset = self.get_base_queryset()

        if form.is_valid():
            queryset = self.apply_filters(queryset, form.cleaned_data)

        queryset = queryset.order_by("-created_at")

        paginator = Paginator(queryset, 10)
        page_number = self.request.GET.get("page")
        page_obj = paginator.get_page(page_number)

        query_params = self.request.GET.copy()
        if "page" in query_params:
            query_params.pop("page")
        query_string = query_params.urlencode()

        context["form"] = form
        context["page_obj"] = page_obj
        context["report_items"] = page_obj.object_list
        context["query_string"] = query_string
        context["generated_at"] = timezone.now()

        context["total_count"] = queryset.count()
        context["closed_count"] = queryset.filter(closed_at__isnull=False).count()
        context["open_count"] = queryset.filter(closed_at__isnull=True).count()
        context["overdue_count"] = queryset.filter(
            deadline__lt=timezone.now(),
            closed_at__isnull=True,
        ).count()

        context["by_status"] = (
            queryset.values("status__name")
            .annotate(total=Count("id"))
            .order_by("-total", "status__name")
        )

        context["by_priority"] = (
            queryset.values("priority__name")
            .annotate(total=Count("id"))
            .order_by("-total", "priority__name")
        )

        context["by_contractor"] = (
            queryset.values("contractor__company_name")
            .annotate(total=Count("id"))
            .order_by("-total", "contractor__company_name")
        )

        context["by_assigned_to"] = (
            queryset.values("assigned_to__username")
            .annotate(total=Count("id"))
            .order_by("-total", "assigned_to__username")
        )

        context["overdue_items"] = queryset.filter(
            deadline__lt=timezone.now(),
            closed_at__isnull=True,
        ).order_by("deadline")[:10]

        return context