from django.urls import path

from apps.contractors.views import (
    ContractorCreateView,
    ContractorDetailView,
    ContractorListView,
    ContractorToggleActivityView,
    ContractorUpdateView,
)

app_name = "contractors"

urlpatterns = [
    path("", ContractorListView.as_view(), name="list"),
    path("create/", ContractorCreateView.as_view(), name="create"),
    path("<int:pk>/", ContractorDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", ContractorUpdateView.as_view(), name="edit"),
    path("<int:pk>/toggle-activity/", ContractorToggleActivityView.as_view(), name="toggle_activity"),
]