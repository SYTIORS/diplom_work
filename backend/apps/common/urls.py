from django.urls import path

from apps.common.views import HomePageView

app_name = "common"

urlpatterns = [
    path("", HomePageView.as_view(), name="home"),
]