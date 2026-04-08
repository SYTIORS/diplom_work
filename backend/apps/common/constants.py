from django.db import models


class BaseStatusChoices(models.TextChoices):
    ACTIVE = "active", "Активный"
    INACTIVE = "inactive", "Неактивный"


class UserRoleChoices(models.TextChoices):
    ADMIN = "admin", "Администратор"
    MANAGER = "manager", "Менеджер"
    EXECUTOR = "executor", "Исполнитель"
    VIEWER = "viewer", "Наблюдатель"


DEFAULT_PAGINATION_SIZE = 10
MAX_PAGINATION_SIZE = 100

DATE_FORMAT = "%d.%m.%Y"
DATETIME_FORMAT = "%d.%m.%Y %H:%M"