from django.views.generic import TemplateView


class HomePageView(TemplateView):
    template_name = "common/home.html"
    extra_context = {
        "page_title": "Главная страница",
    }