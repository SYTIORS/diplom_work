from django.views.generic import TemplateView


class RequestListView(TemplateView):
    template_name = "requests_app/list.html"
    extra_context = {
        "page_title": "Заявки",
    }