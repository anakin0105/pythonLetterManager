from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings

from .models import Mailing
from .forms import MailingForm
from attempts.models import Attempt


class OwnerRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        return obj.owner == self.request.user or self.request.user.is_manager


class MailingListView(LoginRequiredMixin, ListView):
    model = Mailing
    template_name = "mailings/mailing_list.html"
    context_object_name = "mailings"
    ordering = ["-created_at"]
    login_url = "users:login"

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_manager:
            for mailing in qs:
                mailing.update_status()
            return qs
        qs = qs.filter(owner=self.request.user)
        for mailing in qs:
            mailing.update_status()
        return qs


class MailingCreateView(LoginRequiredMixin, CreateView):
    model = Mailing
    form_class = MailingForm
    template_name = "mailings/mailing_form.html"
    success_url = reverse_lazy("mailing_list")
    login_url = "users:login"

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        self.object.update_status()
        messages.success(self.request, "Рассылка успешно создана.")
        return response


class MailingUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Mailing
    form_class = MailingForm
    template_name = "mailings/mailing_form.html"
    success_url = reverse_lazy("mailing_list")
    login_url = "users:login"

    def form_valid(self, form):
        response = super().form_valid(form)
        self.object.update_status()
        messages.success(self.request, "Рассылка обновлена.")
        return response


class MailingDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Mailing
    template_name = "mailings/mailing_confirm_delete.html"
    success_url = reverse_lazy("mailing_list")
    login_url = "users:login"


@login_required
def send_mailing(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk)

    # Только владелец или менеджер
    if mailing.owner != request.user and not request.user.is_manager:
        messages.error(request, "Недостаточно прав.")
        return redirect("mailing_list")

    mailing.update_status()

    if not mailing.is_active:
        messages.error(
            request,
            f"Рассылка сейчас не активна. Статус: {mailing.get_status()}. "
            f"Окно: {mailing.start_time} — {mailing.end_time}."
        )
        return redirect("mailing_list")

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
        except Exception as e:
            attempts_to_create.append(
                Attempt(
                    mailing=mailing,
                    status="Не успешно",
                    server_response=str(e)[:500],
                )
            )
            error_count += 1

    if attempts_to_create:
        Attempt.objects.bulk_create(attempts_to_create)

    messages.success(
        request,
        f"Рассылка #{mailing.pk} завершена. Успешно: {success_count}, ошибок: {error_count}."
    )
    return redirect("mailing_list")


@login_required
def disable_mailing(request, pk):
    """Отключение рассылки — только для менеджера"""
    if not request.user.is_manager:
        messages.error(request, "Недостаточно прав.")
        return redirect("mailing_list")

    mailing = get_object_or_404(Mailing, pk=pk)
    mailing.disable()
    messages.success(request, f"Рассылка #{mailing.pk} отключена.")
    return redirect("mailing_list")