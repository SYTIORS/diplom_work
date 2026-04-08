from django.views.generic import TemplateView


class ReferenceIndexView(TemplateView):
    template_name = "references/index.html"
    extra_context = {
        "page_title": "Справочники",
    }