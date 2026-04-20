from django.urls import path

from apps.requests_app.views import (
    RequestAddCommentView,
    RequestAssignView,
    RequestChangeStatusView,
    RequestCreateView,
    RequestDetailView,
    RequestListView,
    RequestUpdateView,
)

app_name = "requests_app"

urlpatterns = [
    path("", RequestListView.as_view(), name="list"),
    path("create/", RequestCreateView.as_view(), name="create"),
    path("<int:pk>/", RequestDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", RequestUpdateView.as_view(), name="edit"),
    path("<int:pk>/change-status/", RequestChangeStatusView.as_view(), name="change_status"),
    path("<int:pk>/assign/", RequestAssignView.as_view(), name="assign"),
    path("<int:pk>/add-comment/", RequestAddCommentView.as_view(), name="add_comment"),
]