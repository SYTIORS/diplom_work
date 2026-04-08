from django.urls import path

from apps.contractors.views import ContractorListView

app_name = "contractors"

urlpatterns = [
    path("", ContractorListView.as_view(), name="list"),
]