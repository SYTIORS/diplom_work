from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.views.generic import TemplateView, UpdateView, ListView, RedirectView

from apps.accounts.forms import UserLoginForm, UserUpdateForm
from apps.accounts.models import Profile
from apps.accounts.utils import get_user_start_url
from apps.common.mixins import AdminOrManagerRequiredMixin
from apps.common.permissions import (
    get_user_role_code,
    can_manage_users,
    can_manage_references,
    can_manage_contractors,
    can_view_contractors,
    can_create_requests,
    can_view_requests,
    can_assign_requests,
    can_change_request_status,
    can_view_dashboard,
    can_view_reports,
)


class UserLoginView(LoginView):
    template_name = 'registration/login.html'
    authentication_form = UserLoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return get_user_start_url(self.request.user)


class UserLogoutView(LogoutView):
    next_page = reverse_lazy('accounts:login')


class StartRedirectView(LoginRequiredMixin, RedirectView):
    permanent = False
    login_url = reverse_lazy('accounts:login')

    def get_redirect_url(self, *args, **kwargs):
        return get_user_start_url(self.request.user)


class ProfileDetailView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/profile_detail.html'
    login_url = reverse_lazy('accounts:login')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        profile, _ = Profile.objects.get_or_create(user=self.request.user)

        context['user_obj'] = self.request.user
        context['profile'] = profile
        context['role_code'] = get_user_role_code(self.request.user)

        context['permissions_map'] = {
            'Управление пользователями': can_manage_users(self.request.user),
            'Управление справочниками': can_manage_references(self.request.user),
            'Редактирование контрагентов': can_manage_contractors(self.request.user),
            'Просмотр контрагентов': can_view_contractors(self.request.user),
            'Создание заявок': can_create_requests(self.request.user),
            'Просмотр заявок': can_view_requests(self.request.user),
            'Назначение исполнителя': can_assign_requests(self.request.user),
            'Смена статуса заявки': can_change_request_status(self.request.user),
            'Просмотр dashboard': can_view_dashboard(self.request.user),
            'Просмотр отчётов': can_view_reports(self.request.user),
        }
        return context


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    form_class = UserUpdateForm
    template_name = 'accounts/profile_update.html'
    success_url = reverse_lazy('accounts:profile')
    login_url = reverse_lazy('accounts:login')

    def get_object(self, queryset=None):
        return self.request.user


class UsersListView(AdminOrManagerRequiredMixin, ListView):
    model = User
    template_name = 'accounts/users_list.html'
    context_object_name = 'users'
    queryset = User.objects.select_related('profile', 'profile__role').order_by('username')