import os
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.common.models import TimeStampedModel
from apps.contractors.models import Contractor
from apps.references.models import (
    RequestCategory,
    RequestPriority,
    RequestStatus,
)


def request_attachment_upload_path(instance, filename):
    """
    Путь загрузки файла вложения.
    Пример:
    requests/15/2026/04/08/uuid_filename.pdf
    """
    base_name = os.path.basename(filename)
    return (
        f"requests/{instance.request_id}/"
        f"{timezone.now():%Y/%m/%d}/"
        f"{uuid.uuid4().hex}_{base_name}"
    )


class RequestQuerySet(models.QuerySet):
    """
    QuerySet для удобной фильтрации заявок.
    Понадобится позже для dashboard, reports и фильтров.
    """

    def with_related(self):
        return self.select_related(
            "contractor",
            "category",
            "priority",
            "status",
            "created_by",
            "assigned_to",
        )

    def open(self):
        return self.filter(status__is_final=False)

    def closed(self):
        return self.filter(status__is_final=True)

    def overdue(self):
        return self.filter(
            status__is_final=False,
            deadline__isnull=False,
            deadline__lt=timezone.now(),
        )

    def assigned(self):
        return self.filter(assigned_to__isnull=False)

    def unassigned(self):
        return self.filter(assigned_to__isnull=True)


class Request(TimeStampedModel):
    """
    Основная модель заявки.
    """

    registration_number = models.CharField(
        max_length=30,
        unique=True,
        blank=True,
        editable=False,
        db_index=True,
        verbose_name="Регистрационный номер",
        help_text="Формируется автоматически после создания заявки.",
    )
    contractor = models.ForeignKey(
        Contractor,
        on_delete=models.PROTECT,
        related_name="requests",
        verbose_name="Контрагент",
    )
    category = models.ForeignKey(
        RequestCategory,
        on_delete=models.PROTECT,
        related_name="requests",
        verbose_name="Категория",
    )
    priority = models.ForeignKey(
        RequestPriority,
        on_delete=models.PROTECT,
        related_name="requests",
        verbose_name="Приоритет",
    )
    status = models.ForeignKey(
        RequestStatus,
        on_delete=models.PROTECT,
        related_name="requests",
        verbose_name="Статус",
    )
    title = models.CharField(
        max_length=255,
        db_index=True,
        verbose_name="Заголовок заявки",
    )
    description = models.TextField(
        verbose_name="Описание заявки",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_requests",
        verbose_name="Создал",
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="assigned_requests",
        null=True,
        blank=True,
        verbose_name="Назначен исполнителю",
    )
    deadline = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True,
        verbose_name="Срок исполнения",
    )
    closed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Дата закрытия",
    )

    objects = RequestQuerySet.as_manager()

    class Meta:
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"
        ordering = ("-created_at", "-id")
        indexes = [
            models.Index(fields=["registration_number"]),
            models.Index(fields=["status", "deadline"]),
            models.Index(fields=["contractor", "status"]),
            models.Index(fields=["created_by"]),
            models.Index(fields=["assigned_to"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        reg_num = self.registration_number or f"Черновик #{self.pk or 'new'}"
        return f"{reg_num} - {self.title}"

    @property
    def is_closed(self):
        return bool(self.status and self.status.is_final)

    @property
    def is_overdue(self):
        return bool(
            self.deadline
            and not self.is_closed
            and self.deadline < timezone.now()
        )

    def clean(self):
        """
        Базовая валидация модели.
        """
        if self.deadline and self.closed_at and self.closed_at < self.created_at:
            raise ValidationError(
                {"closed_at": "Дата закрытия не может быть раньше даты создания."}
            )

    def generate_registration_number(self):
        """
        Генерация регистрационного номера.
        Формат:
        REQ-YYYYMMDD-00001
        """
        created_dt = self.created_at or timezone.now()
        return f"REQ-{created_dt:%Y%m%d}-{self.pk:05d}"

    def save(self, *args, **kwargs):
        """
        Логика:
        1. Если статус конечный — проставляем closed_at.
        2. Если статус снова не конечный — closed_at очищаем.
        3. После первого сохранения формируем registration_number.
        """
        if self.status_id:
            if self.status.is_final and not self.closed_at:
                self.closed_at = timezone.now()
            elif not self.status.is_final:
                self.closed_at = None

        is_new = self.pk is None
        super().save(*args, **kwargs)

        if is_new and not self.registration_number:
            self.registration_number = self.generate_registration_number()
            self.__class__.objects.filter(pk=self.pk).update(
                registration_number=self.registration_number
            )

    def get_absolute_deadline_status(self):
        """
        Текстовое представление состояния срока.
        Удобно для шаблонов и dashboard.
        """
        if self.is_closed:
            return "closed"
        if self.is_overdue:
            return "overdue"
        if self.deadline:
            return "in_time"
        return "no_deadline"


class RequestHistory(models.Model):
    """
    История изменения заявки.
    В первую очередь фиксирует смену статусов.
    """

    request = models.ForeignKey(
        Request,
        on_delete=models.CASCADE,
        related_name="history",
        verbose_name="Заявка",
    )
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="request_history_entries",
        null=True,
        blank=True,
        verbose_name="Кто изменил",
    )
    old_status = models.ForeignKey(
        RequestStatus,
        on_delete=models.PROTECT,
        related_name="history_old_status_entries",
        null=True,
        blank=True,
        verbose_name="Старый статус",
    )
    new_status = models.ForeignKey(
        RequestStatus,
        on_delete=models.PROTECT,
        related_name="history_new_status_entries",
        verbose_name="Новый статус",
    )
    comment = models.TextField(
        blank=True,
        verbose_name="Комментарий к изменению",
    )
    changed_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата изменения",
    )

    class Meta:
        verbose_name = "История заявки"
        verbose_name_plural = "История заявок"
        ordering = ("-changed_at", "-id")
        indexes = [
            models.Index(fields=["request", "changed_at"]),
            models.Index(fields=["changed_by"]),
        ]

    def __str__(self):
        old_status_name = self.old_status.name if self.old_status else "—"
        return f"{self.request.registration_number}: {old_status_name} -> {self.new_status.name}"


class RequestComment(models.Model):
    """
    Комментарии к заявке.
    """

    request = models.ForeignKey(
        Request,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Заявка",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="request_comments",
        null=True,
        blank=True,
        verbose_name="Автор",
    )
    text = models.TextField(
        verbose_name="Текст комментария",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )

    class Meta:
        verbose_name = "Комментарий к заявке"
        verbose_name_plural = "Комментарии к заявкам"
        ordering = ("created_at", "id")
        indexes = [
            models.Index(fields=["request", "created_at"]),
            models.Index(fields=["author"]),
        ]

    def __str__(self):
        author_name = self.author.username if self.author else "Удалённый пользователь"
        return f"Комментарий {author_name} к {self.request.registration_number}"


class RequestAttachment(models.Model):
    """
    Вложения к заявке.
    """

    request = models.ForeignKey(
        Request,
        on_delete=models.CASCADE,
        related_name="attachments",
        verbose_name="Заявка",
    )
    file = models.FileField(
        upload_to=request_attachment_upload_path,
        verbose_name="Файл",
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="uploaded_request_attachments",
        null=True,
        blank=True,
        verbose_name="Загрузил",
    )
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата загрузки",
    )

    class Meta:
        verbose_name = "Вложение заявки"
        verbose_name_plural = "Вложения заявок"
        ordering = ("-uploaded_at", "-id")
        indexes = [
            models.Index(fields=["request", "uploaded_at"]),
            models.Index(fields=["uploaded_by"]),
        ]

    def __str__(self):
        return f"Вложение к {self.request.registration_number}"

    @property
    def filename(self):
        return os.path.basename(self.file.name)