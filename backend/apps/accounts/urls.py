from django.urls import path

from apps.accounts.views import AccountsIndexView

app_name = "accounts"

urlpatterns = [
    path("", AccountsIndexView.as_view(), name="index"),
]