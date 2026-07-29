from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Client
from .forms import ClientForm


class ClientListView(ListView):
    model = Client
    template_name = 'clients/client_list.html'
    context_object_name = 'clients'
    paginate_by = 20
    ordering = ['-created_at']


class ClientCreateView(CreateView):
    model = Client
    form_class = ClientForm
    template_name = 'clients/client_form.html'
    success_url = reverse_lazy('client_list')

    def form_valid(self, form):
        messages.success(self.request, f'Клиент «{form.instance.full_name}» успешно добавлен.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, 'Не удалось сохранить. Проверьте ошибки в форме.')
        return super().form_invalid(form)


class ClientUpdateView(UpdateView):
    model = Client
    form_class = ClientForm
    template_name = 'clients/client_form.html'
    success_url = reverse_lazy('client_list')

    def form_valid(self, form):
        messages.success(self.request, f'Клиент «{form.instance.full_name}» обновлён.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, 'Не удалось сохранить. Проверьте ошибки в форме.')
        return super().form_invalid(form)


class ClientDeleteView(DeleteView):
    model = Client
    template_name = 'clients/client_confirm_delete.html'
    success_url = reverse_lazy('client_list')

    def form_valid(self, form):
        messages.success(self.request, f'Клиент «{self.object.full_name}» удалён.')
        return super().form_valid(form)
