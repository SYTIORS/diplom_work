from django.views.generic import TemplateView


class AccountsIndexView(TemplateView):
    template_name = "accounts/index.html"
    extra_context = {
        "page_title": "Пользователи и роли",
    }