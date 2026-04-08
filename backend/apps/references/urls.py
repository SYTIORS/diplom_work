from django.urls import path

from apps.references.views import ReferenceIndexView

app_name = "references"

urlpatterns = [
    path("", ReferenceIndexView.as_view(), name="index"),
]