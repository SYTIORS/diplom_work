from django.db import models

from apps.common.models import TimeStampedModel, ActiveModel


class BaseReferenceModel(TimeStampedModel, ActiveModel):
    """
    Базовая абстрактная модель для справочников.
    """

    code = models.SlugField(
        max_length=50,
        unique=True,
        verbose_name="Код"
    )
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Наименование"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание"
    )
    sort_order = models.PositiveIntegerField(
        default=0,
        verbose_name="Порядок сортировки"
    )

    class Meta:
        abstract = True
        ordering = ("sort_order", "name")

    def __str__(self):
        return self.name


class RequestCategory(BaseReferenceModel):
    """
    Категория заявки.
    Например: техническая, финансовая, договорная и т.д.
    """

    class Meta(BaseReferenceModel.Meta):
        verbose_name = "Категория заявки"
        verbose_name_plural = "Категории заявок"


class RequestPriority(BaseReferenceModel):
    """
    Приоритет заявки.
    Например: низкий, средний, высокий, критический.
    """

    level = models.PositiveSmallIntegerField(
        default=1,
        verbose_name="Уровень приоритета"
    )
    color = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Цвет для интерфейса"
    )

    class Meta(BaseReferenceModel.Meta):
        verbose_name = "Приоритет заявки"
        verbose_name_plural = "Приоритеты заявок"


class RequestStatus(BaseReferenceModel):
    """
    Статус заявки.
    Например: новая, в работе, закрыта, отменена.
    """

    is_initial = models.BooleanField(
        default=False,
        verbose_name="Начальный статус"
    )
    is_final = models.BooleanField(
        default=False,
        verbose_name="Конечный статус"
    )
    color = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Цвет для интерфейса"
    )

    class Meta(BaseReferenceModel.Meta):
        verbose_name = "Статус заявки"
        verbose_name_plural = "Статусы заявок"