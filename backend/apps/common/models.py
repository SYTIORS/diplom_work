from django.db import models


class TimeStampedModel(models.Model):
    """
    Абстрактная модель для автоматического хранения
    даты создания и даты обновления записи.
    """

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата обновления"
    )

    class Meta:
        abstract = True


class ActiveModel(models.Model):
    """
    Абстрактная модель для признака активности записи.
    """

    is_active = models.BooleanField(
        default=True,
        verbose_name="Активна"
    )

    class Meta:
        abstract = True