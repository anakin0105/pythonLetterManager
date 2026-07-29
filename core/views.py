from django.views.generic import TemplateView
from django.utils import timezone
from django.db.models import Count, Q
from django.core.cache import cache
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page

from mailings.models import Mailing
from clients.models import Client
from attempts.models import Attempt


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.now()

        # Данные из кеша (60 секунд)
        context["total_mailings"] = cache.get_or_set(
            "home_total_mailings",
            Mailing.objects.count,
            60,
        )
        context["active_mailings"] = cache.get_or_set(
            "home_active_mailings",
            lambda: Mailing.objects.filter(
                start_time__lte=now,
                end_time__gte=now,
            ).count(),
            60,
        )
        context["total_clients"] = cache.get_or_set(
            "home_total_clients",
            Client.objects.count,
            60,
        )

        total_attempts = Attempt.objects.count()
        success_attempts = Attempt.objects.filter(status="Успешно").count()
        context["success_rate"] = (
            round(success_attempts / total_attempts * 100, 1)
            if total_attempts > 0 else 0
        )

        context["latest_mailings"] = (
            Mailing.objects.select_related("message")
            .order_by("-created_at")[:5]
        )

        return context


@method_decorator(cache_page(60), name="dispatch")  # вся страница на 60 сек
class StatisticsView(TemplateView):
    template_name = "core/statistics.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.now()

        context["total_mailings"] = Mailing.objects.count()
        context["active_mailings"] = Mailing.objects.filter(
            start_time__lte=now,
            end_time__gte=now,
        ).count()
        context["total_clients"] = Client.objects.count()

        total_attempts = Attempt.objects.count()
        success_attempts = Attempt.objects.filter(status="Успешно").count()
        fail_attempts = Attempt.objects.filter(status="Не успешно").count()

        context["total_attempts"] = total_attempts
        context["success_attempts"] = success_attempts
        context["fail_attempts"] = fail_attempts
        context["success_rate"] = (
            round(success_attempts / total_attempts * 100, 1)
            if total_attempts > 0 else 0
        )

        context["top_mailings"] = (
            Mailing.objects
            .annotate(
                total=Count("attempt"),
                success=Count("attempt", filter=Q(attempt__status="Успешно")),
            )
            .filter(total__gt=0)
            .order_by("-success")[:10]
        )

        return context