from django.views.generic import ListView
from .models import Attempt


class AttemptListView(ListView):
    model = Attempt
    template_name = 'attempts/attempt_list.html'
    context_object_name = 'attempts'
    ordering = ['-attempt_time']
    paginate_by = 30

    def get_queryset(self):
        qs = super().get_queryset().select_related('mailing', 'mailing__message')
        status = self.request.GET.get('status')
        if status == 'success':
            qs = qs.filter(status='Успешно')
        elif status == 'fail':
            qs = qs.filter(status='Не успешно')
        return qs
