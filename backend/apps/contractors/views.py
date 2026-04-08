from django.views.generic import TemplateView


class ContractorListView(TemplateView):
    template_name = "contractors/list.html"
    extra_context = {
        "page_title": "Контрагенты",
    }