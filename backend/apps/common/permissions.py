from typing import Iterable

from django.contrib.auth.models import AnonymousUser


ROLE_ALIASES = {
    'admin': {'admin', 'administrator', 'администратор'},
    'manager': {'manager', 'менеджер', 'operator', 'оператор'},
    'executor': {'executor', 'исполнитель', 'specialist', 'специалист'},
    'viewer': {'viewer', 'наблюдатель', 'analyst', 'аналитик'},
}


def _normalize_role_value(value: str | None) -> str | None:
    if not value:
        return None

    prepared = str(value).strip().lower()

    for canonical_role, aliases in ROLE_ALIASES.items():
        if prepared in aliases:
            return canonical_role

    return prepared


def get_user_role_code(user) -> str | None:
    if not user or isinstance(user, AnonymousUser) or not user.is_authenticated:
        return None

    profile = getattr(user, 'profile', None)
    if not profile:
        return None

    role = getattr(profile, 'role', None)
    if not role:
        return None

    role_code = getattr(role, 'code', None)
    role_name = getattr(role, 'name', None)

    return _normalize_role_value(role_code) or _normalize_role_value(role_name)


def user_has_any_role(user, roles: Iterable[str]) -> bool:
    normalized_user_role = get_user_role_code(user)
    normalized_required_roles = {
        _normalize_role_value(role) for role in roles if role
    }

    return normalized_user_role in normalized_required_roles


def user_has_role(user, role: str) -> bool:
    return user_has_any_role(user, [role])


def is_admin(user) -> bool:
    return user_has_role(user, 'admin')


def is_manager(user) -> bool:
    return user_has_role(user, 'manager')


def is_executor(user) -> bool:
    return user_has_role(user, 'executor')


def is_viewer(user) -> bool:
    return user_has_role(user, 'viewer')


def is_admin_or_manager(user) -> bool:
    return user_has_any_role(user, ['admin', 'manager'])


def can_manage_users(user) -> bool:
    return is_admin(user)


def can_manage_references(user) -> bool:
    return is_admin(user)


def can_manage_contractors(user) -> bool:
    return user_has_any_role(user, ['admin', 'manager'])


def can_view_contractors(user) -> bool:
    return user_has_any_role(user, ['admin', 'manager', 'executor', 'viewer'])


def can_create_requests(user) -> bool:
    return user_has_any_role(user, ['admin', 'manager', 'executor'])


def can_view_requests(user) -> bool:
    return user_has_any_role(user, ['admin', 'manager', 'executor', 'viewer'])


def can_assign_requests(user) -> bool:
    return user_has_any_role(user, ['admin', 'manager'])


def can_change_request_status(user) -> bool:
    return user_has_any_role(user, ['admin', 'manager', 'executor'])


def can_view_dashboard(user) -> bool:
    return user_has_any_role(user, ['admin', 'manager', 'executor', 'viewer'])


def can_view_reports(user) -> bool:
    return user_has_any_role(user, ['admin', 'manager', 'viewer'])