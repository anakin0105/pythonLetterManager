from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Message
from .forms import MessageForm


class MessageListView(ListView):
    model = Message
    template_name = 'messages_app/message_list.html'
    context_object_name = 'message_list'   # НЕ 'messages' — конфликт с django.contrib.messages
    ordering = ['-created_at']
    paginate_by = 12


class MessageCreateView(CreateView):
    model = Message
    form_class = MessageForm
    template_name = 'messages_app/message_form.html'
    success_url = reverse_lazy('message_list')

    def form_valid(self, form):
        messages.success(self.request, f'Сообщение «{form.instance.subject}» успешно создано.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, 'Не удалось сохранить. Проверьте ошибки в форме.')
        return super().form_invalid(form)


class MessageUpdateView(UpdateView):
    model = Message
    form_class = MessageForm
    template_name = 'messages_app/message_form.html'
    success_url = reverse_lazy('message_list')

    def form_valid(self, form):
        messages.success(self.request, f'Сообщение «{form.instance.subject}» обновлено.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, 'Не удалось сохранить. Проверьте ошибки в форме.')
        return super().form_invalid(form)


class MessageDeleteView(DeleteView):
    model = Message
    template_name = 'messages_app/message_confirm_delete.html'
    success_url = reverse_lazy('message_list')

    def form_valid(self, form):
        messages.success(self.request, f'Сообщение «{self.object.subject}» удалено.')
        return super().form_valid(form)
