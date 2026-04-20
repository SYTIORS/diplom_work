from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from apps.common.permissions import user_has_any_role


def role_required(*roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())

            if not user_has_any_role(request.user, roles):
                raise PermissionDenied("У вас нет прав для доступа к этой странице.")

            return view_func(request, *args, **kwargs)

        return _wrapped_view

    return decorator


def permission_required(permission_check):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())

            if not callable(permission_check):
                raise PermissionDenied("Некорректная проверка прав доступа.")

            if not permission_check(request.user):
                raise PermissionDenied("У вас нет прав для выполнения этого действия.")

            return view_func(request, *args, **kwargs)

        return _wrapped_view

    return decorator