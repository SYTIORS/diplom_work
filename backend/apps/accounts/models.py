from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel, ActiveModel


class Role(TimeStampedModel, ActiveModel):
    """
    Роль пользователя в системе.
    Нужна для разграничения доступа на уровне бизнес-логики.
    """

    code = models.SlugField(
        max_length=50,
        unique=True,
        verbose_name="Код роли"
    )
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Название роли"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание"
    )

    class Meta:
        verbose_name = "Роль"
        verbose_name_plural = "Роли"
        ordering = ("name",)

    def __str__(self):
        return self.name


class Profile(TimeStampedModel):
    """
    Профиль пользователя.
    Расширяет стандартную модель User.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
        verbose_name="Пользователь"
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name="profiles",
        null=True,
        blank=True,
        verbose_name="Роль"
    )
    middle_name = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Отчество"
    )
    phone = models.CharField(
        max_length=30,
        blank=True,
        verbose_name="Телефон"
    )
    position = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Должность"
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Профиль активен"
    )

    class Meta:
        verbose_name = "Профиль пользователя"
        verbose_name_plural = "Профили пользователей"
        ordering = ("user__username",)

    def __str__(self):
        full_name = self.user.get_full_name().strip()
        if full_name:
            return full_name
        return self.user.username

    @property
    def full_name(self):
        parts = [
            self.user.last_name,
            self.user.first_name,
            self.middle_name,
        ]
        return " ".join(part for part in parts if part).strip()