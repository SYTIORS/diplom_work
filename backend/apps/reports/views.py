from django.views.generic import TemplateView


class ReportsIndexView(TemplateView):
    template_name = "reports/index.html"
    extra_context = {
        "page_title": "Отчёты",
    }