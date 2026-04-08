from django.views.generic import TemplateView


class DashboardIndexView(TemplateView):
    template_name = "dashboard/index.html"
    extra_context = {
        "page_title": "Мониторинг",
    }