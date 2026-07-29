from django.db import models
from django.utils import timezone
from clients.models import Client
from messages_app.models import Message
from django.conf import settings


class Mailing(models.Model):
    STATUS_CREATED = 'Создана'
    STATUS_STARTED = 'Запущена'
    STATUS_FINISHED = 'Завершена'

    STATUS_CHOICES = [
        (STATUS_CREATED, 'Создана'),
        (STATUS_STARTED, 'Запущена'),
        (STATUS_FINISHED, 'Завершена'),
    ]

    start_time = models.DateTimeField(verbose_name="Дата и время начала отправки")
    end_time = models.DateTimeField(verbose_name="Дата и время окончания отправки")
    # Храним статус, но рекомендуем обновлять динамически
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CREATED,
        verbose_name="Статус"
    )
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        verbose_name="Сообщение",
        related_name='mailings'
    )
    recipients = models.ManyToManyField(
        Client,
        verbose_name="Получатели",
        related_name='mailings'
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mailings",
        verbose_name="Владелец",
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        ordering = ['-created_at']

    def __str__(self):
        return f"Рассылка #{self.pk} — {self.message.subject if self.message_id else 'без сообщения'}"

    def get_status(self):
        """Динамический расчёт статуса по ТЗ"""
        now = timezone.now()
        if now < self.start_time:
            return self.STATUS_CREATED
        elif self.start_time <= now <= self.end_time:
            return self.STATUS_STARTED
        else:
            return self.STATUS_FINISHED

    def update_status(self):
        """Обновляет поле status в БД"""
        new_status = self.get_status()
        if self.status != new_status:
            self.status = new_status
            self.save(update_fields=['status', 'updated_at'])
        return self.status

    @property
    def is_active(self):
        """Можно ли сейчас отправлять"""
        now = timezone.now()
        return self.start_time <= now <= self.end_time

    @property
    def recipients_count(self):
        return self.recipients.count()

    def disable(self):
        """Отключение рассылки менеджером"""
        self.status = self.STATUS_FINISHED
        self.save(update_fields=["status", "updated_at"])