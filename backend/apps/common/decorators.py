from functools import wraps

from django.core.exceptions import PermissionDenied


def staff_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            raise PermissionDenied("Пользователь не авторизован.")

        if not request.user.is_staff and not request.user.is_superuser:
            raise PermissionDenied("У вас нет прав доступа.")

        return view_func(request, *args, **kwargs)

    return _wrapped_view