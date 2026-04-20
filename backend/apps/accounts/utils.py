from django.urls import reverse

from apps.common.permissions import get_user_role_code


def get_user_start_url(user) -> str:
    """
    Определяет стартовую страницу пользователя после входа в систему.
    """

    if not user.is_authenticated:
        return reverse('accounts:login')

    if user.is_superuser:
        return reverse('dashboard:home')

    role_code = get_user_role_code(user)

    landing_map = {
        'admin': reverse('dashboard:home'),
        'manager': reverse('dashboard:home'),
        'executor': reverse('requests_app:request_list'),
        'viewer': reverse('reports:home'),
    }

    return landing_map.get(role_code, reverse('accounts:profile'))