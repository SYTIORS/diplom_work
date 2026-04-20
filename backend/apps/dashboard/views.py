from datetime import timedelta

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from django.views.generic import TemplateView

from apps.common.mixins import PageTitleMixin
from apps.requests_app.models import Request


class DashboardView(LoginRequiredMixin, PageTitleMixin, TemplateView):
    template_name = "dashboard/dashboard.html"
    page_title = "Мониторинг заявок"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        now = timezone.now()
        today = timezone.localdate()

        queryset = Request.objects.select_related(
            "contractor",
            "status",
            "priority",
            "assigned_to",
            "created_by",
        )

        context["total_requests_count"] = queryset.count()
        context["new_today_count"] = queryset.filter(created_at__date=today).count()
        context["open_requests_count"] = queryset.filter(closed_at__isnull=True).count()
        context["closed_requests_count"] = queryset.filter(closed_at__isnull=False).count()
        context["overdue_requests_count"] = queryset.filter(
            deadline__lt=now,
            closed_at__isnull=True,
        ).count()
        context["unassigned_requests_count"] = queryset.filter(
            assigned_to__isnull=True,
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

        context["by_assigned_to"] = (
            queryset.values("assigned_to__username")
            .annotate(total=Count("id"))
            .order_by("-total", "assigned_to__username")
        )

        context["top_contractors"] = (
            queryset.values("contractor__company_name")
            .annotate(total=Count("id"))
            .order_by("-total", "contractor__company_name")[:10]
        )

        start_day = today - timedelta(days=6)
        context["daily_created"] = (
            queryset.filter(created_at__date__gte=start_day)
            .annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(total=Count("id"))
            .order_by("day")
        )

        context["recent_requests"] = queryset.order_by("-created_at")[:10]

        return context