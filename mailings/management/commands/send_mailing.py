from django.core.management.base import BaseCommand, CommandError
from django.core.mail import send_mail
from django.conf import settings

from mailings.models import Mailing
from attempts.models import Attempt


class Command(BaseCommand):
    help = "Отправка рассылки по ID. Пример: python manage.py send_mailing 1"

    def add_arguments(self, parser):
        parser.add_argument("mailing_id", type=int, help="ID рассылки")

    def handle(self, *args, **options):
        mailing_id = options["mailing_id"]

        try:
            mailing = Mailing.objects.get(pk=mailing_id)
        except Mailing.DoesNotExist:
            raise CommandError(f"Рассылка с ID={mailing_id} не найдена")

        mailing.update_status()

        if not mailing.is_active:
            raise CommandError(
                f"Рассылка неактивна. Статус: {mailing.get_status()}. "
                f"Окно: {mailing.start_time} — {mailing.end_time}"
            )

        success_count = 0
        error_count = 0
        attempts_to_create = []

        for client in mailing.recipients.all():
            try:
                send_mail(
                    subject=mailing.message.subject,
                    message=mailing.message.body,
                    from_email=settings.DEFAULT_FROM_EMAIL or settings.EMAIL_HOST_USER,
                    recipient_list=[client.email],
                    fail_silently=False,
                )
                attempts_to_create.append(
                    Attempt(
                        mailing=mailing,
                        status="Успешно",
                        server_response="Письмо отправлено успешно (250 OK)",
                    )
                )
                success_count += 1
                self.stdout.write(f"  ✓ {client.email}")
            except Exception as e:
                attempts_to_create.append(
                    Attempt(
                        mailing=mailing,
                        status="Не успешно",
                        server_response=str(e)[:500],
                    )
                )
                error_count += 1
                self.stderr.write(f"  ✗ {client.email}: {e}")

        if attempts_to_create:
            Attempt.objects.bulk_create(attempts_to_create)

        self.stdout.write(self.style.SUCCESS(
            f"\nРассылка #{mailing.pk} завершена. "
            f"Успешно: {success_count}, ошибок: {error_count}"
        ))