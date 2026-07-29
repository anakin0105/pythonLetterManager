from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Client
from .forms import ClientForm


class OwnerRequiredMixin(UserPassesTestMixin):
    """Редактировать/удалять может только владелец или менеджер"""
    def test_func(self):
        obj = self.get_object()
        return obj.owner == self.request.user or self.request.user.is_manager


class ClientListView(LoginRequiredMixin, ListView):
    model = Client
    template_name = "clients/client_list.html"
    context_object_name = "clients"
    paginate_by = 20
    ordering = ["-created_at"]
    login_url = "users:login"

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_manager:
            return qs
        return qs.filter(owner=self.request.user)


class ClientCreateView(LoginRequiredMixin, CreateView):
    model = Client
    form_class = ClientForm
    template_name = "clients/client_form.html"
    success_url = reverse_lazy("client_list")
    login_url = "users:login"

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, f"Клиент «{form.instance.full_name}» успешно добавлен.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Не удалось сохранить. Проверьте ошибки в форме.")
        return super().form_invalid(form)


class ClientUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Client
    form_class = ClientForm
    template_name = "clients/client_form.html"
    success_url = reverse_lazy("client_list")
    login_url = "users:login"

    def form_valid(self, form):
        messages.success(self.request, f"Клиент «{form.instance.full_name}» обновлён.")
        return super().form_valid(form)


class ClientDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Client
    template_name = "clients/client_confirm_delete.html"
    success_url = reverse_lazy("client_list")
    login_url = "users:login"

    def form_valid(self, form):
        messages.success(self.request, f"Клиент «{self.object.full_name}» удалён.")
        return super().form_valid(form)