from secrets import token_hex

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView, PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, UpdateView

from .forms import UserRegisterForm, UserLoginForm, UserProfileForm
from .models import User
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages

class UserLoginView(LoginView):
    template_name = "users/login.html"
    authentication_form = UserLoginForm
    redirect_authenticated_user = True


class UserLogoutView(LogoutView):
    next_page = reverse_lazy("users:login")


class UserCreateView(CreateView):
    model = User
    form_class = UserRegisterForm
    template_name = "users/register.html"
    success_url = reverse_lazy("users:login")

    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_active = False
        user.token = token_hex(32)
        user.save()

        host = self.request.get_host()
        confirmation_url = f"http://{host}/users/email_confirm/{user.token}/"

        send_mail(
            subject="Подтверждение регистрации — Сервис Рассылок",
            message=(
                f"Здравствуйте!\n\n"
                f"Для завершения регистрации перейдите по ссылке:\n"
                f"{confirmation_url}\n\n"
                f"Если вы не регистрировались — просто проигнорируйте это письмо.\n"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL or settings.EMAIL_HOST_USER,
            recipient_list=[user.email],
            fail_silently=False,
        )

        messages.success(
            self.request,
            "Регистрация почти завершена! Проверьте почту и подтвердите email."
        )
        return super().form_valid(form)


def email_verification(request, token):
    user = get_object_or_404(User, token=token)
    if not user.is_active:
        user.is_active = True
        user.token = None
        user.save()
        messages.success(request, "Email подтверждён! Теперь можно войти.")
    return redirect(reverse("users:login"))


class UserProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = UserProfileForm
    template_name = "users/profile.html"
    success_url = reverse_lazy("users:profile")
    login_url = "users:login"

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Профиль обновлён.")
        return super().form_valid(form)


class UserPasswordResetView(PasswordResetView):
    template_name = "users/password_reset.html"
    email_template_name = "users/password_reset_email.txt"
    subject_template_name = "users/password_reset_subject.txt"
    success_url = reverse_lazy("users:password_reset_done")


class UserPasswordResetDoneView(PasswordResetDoneView):
    template_name = "users/password_reset_done.html"


class UserPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "users/password_reset_confirm.html"
    success_url = reverse_lazy("users:password_reset_complete")


class UserPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "users/password_reset_complete.html"
class ManagerRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_manager


class UserListView(LoginRequiredMixin, ManagerRequiredMixin, ListView):
    model = User
    template_name = "users/user_list.html"
    context_object_name = "users"
    ordering = ["-date_joined"]
    login_url = "users:login"


@login_required
def block_user(request, pk):
    if not request.user.is_manager:
        messages.error(request, "Недостаточно прав.")
        return redirect("home")

    user = get_object_or_404(User, pk=pk)
    if user == request.user:
        messages.error(request, "Нельзя заблокировать самого себя.")
        return redirect("users:user_list")

    user.is_blocked = True
    user.is_active = False
    user.save()
    messages.success(request, f"Пользователь {user.email} заблокирован.")
    return redirect("users:user_list")


@login_required
def unblock_user(request, pk):
    if not request.user.is_manager:
        messages.error(request, "Недостаточно прав.")
        return redirect("home")

    user = get_object_or_404(User, pk=pk)
    user.is_blocked = False
    user.is_active = True
    user.save()
    messages.success(request, f"Пользователь {user.email} разблокирован.")
    return redirect("users:user_list")