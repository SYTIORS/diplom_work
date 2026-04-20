from django.urls import path

from apps.references.views import (
    RequestCategoryCreateView,
    RequestCategoryListView,
    RequestCategoryUpdateView,
    RequestPriorityCreateView,
    RequestPriorityListView,
    RequestPriorityUpdateView,
    RequestStatusCreateView,
    RequestStatusListView,
    RequestStatusUpdateView,
)

app_name = "references"

urlpatterns = [
    path("categories/", RequestCategoryListView.as_view(), name="category_list"),
    path("categories/create/", RequestCategoryCreateView.as_view(), name="category_create"),
    path("categories/<int:pk>/edit/", RequestCategoryUpdateView.as_view(), name="category_edit"),

    path("priorities/", RequestPriorityListView.as_view(), name="priority_list"),
    path("priorities/create/", RequestPriorityCreateView.as_view(), name="priority_create"),
    path("priorities/<int:pk>/edit/", RequestPriorityUpdateView.as_view(), name="priority_edit"),

    path("statuses/", RequestStatusListView.as_view(), name="status_list"),
    path("statuses/create/", RequestStatusCreateView.as_view(), name="status_create"),
    path("statuses/<int:pk>/edit/", RequestStatusUpdateView.as_view(), name="status_edit"),
]