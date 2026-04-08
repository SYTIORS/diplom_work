from django.urls import path

from apps.requests_app.views import RequestListView

app_name = "requests"

urlpatterns = [
    path("", RequestListView.as_view(), name="list"),
]