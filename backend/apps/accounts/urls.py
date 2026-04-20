from django.urls import path

from apps.accounts.views import (
    UserLoginView,
    UserLogoutView,
    StartRedirectView,
    ProfileDetailView,
    ProfileUpdateView,
    UsersListView,
)

app_name = 'accounts'

urlpatterns = [
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', UserLogoutView.as_view(), name='logout'),
    path('start/', StartRedirectView.as_view(), name='start'),
    path('profile/', ProfileDetailView.as_view(), name='profile'),
    path('profile/edit/', ProfileUpdateView.as_view(), name='profile_edit'),
    path('users/', UsersListView.as_view(), name='users_list'),
]