from django.views.generic import TemplateView
from django.utils import timezone
from django.db.models import Count, Q

from mailings.models import Mailing
from clients.models import Client
from attempts.models import Attempt


class HomeView(TemplateView):
    template_name = 'core/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.now()

        context['total_mailings'] = Mailing.objects.count()
        context['active_mailings'] = Mailing.objects.filter(
            start_time__lte=now,
            end_time__gte=now
        ).count()
        context['total_clients'] = Client.objects.count()

        # Успешность
        total_attempts = Attempt.objects.count()
        success_attempts = Attempt.objects.filter(status='Успешно').count()
        if total_attempts > 0:
            context['success_rate'] = round(success_attempts / total_attempts * 100, 1)
        else:
            context['success_rate'] = 0

        # Последние рассылки
        context['latest_mailings'] = Mailing.objects.select_related('message').order_by('-created_at')[:5]

        return context


class StatisticsView(TemplateView):
    template_name = 'core/statistics.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.now()

        context['total_mailings'] = Mailing.objects.count()
        context['active_mailings'] = Mailing.objects.filter(
            start_time__lte=now,
            end_time__gte=now
        ).count()
        context['total_clients'] = Client.objects.count()

        total_attempts = Attempt.objects.count()
        success_attempts = Attempt.objects.filter(status='Успешно').count()
        fail_attempts = Attempt.objects.filter(status='Не успешно').count()

        context['total_attempts'] = total_attempts
        context['success_attempts'] = success_attempts
        context['fail_attempts'] = fail_attempts

        if total_attempts > 0:
            context['success_rate'] = round(success_attempts / total_attempts * 100, 1)
        else:
            context['success_rate'] = 0

        # Топ рассылок по успешности
        context['top_mailings'] = (
            Mailing.objects
            .annotate(
                total=Count('attempt'),
                success=Count('attempt', filter=Q(attempt__status='Успешно'))
            )
            .filter(total__gt=0)
            .order_by('-success')[:10]
        )

        return context
