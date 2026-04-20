from django.db import models

from apps.common.models import TimeStampedModel, ActiveModel


class Contractor(TimeStampedModel, ActiveModel):
    """
    Контрагент, от которого поступают заявки.
    """

    company_name = models.CharField(
        max_length=255,
        db_index=True,
        verbose_name="Наименование компании"
    )
    contractor_code = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        verbose_name="Код контрагента"
    )
    tax_number = models.CharField(
        max_length=20,
        unique=True,
        db_index=True,
        verbose_name="Налоговый номер"
    )
    address = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Адрес"
    )
    phone = models.CharField(
        max_length=30,
        blank=True,
        verbose_name="Телефон"
    )
    email = models.EmailField(
        blank=True,
        verbose_name="Email"
    )
    contact_person = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Контактное лицо"
    )

    class Meta:
        verbose_name = "Контрагент"
        verbose_name_plural = "Контрагенты"
        ordering = ("company_name",)

    def __str__(self):
        return f"{self.company_name} ({self.contractor_code})"