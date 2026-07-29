from django import forms
from django.utils import timezone
from .models import Mailing


class MailingForm(forms.ModelForm):
    class Meta:
        model = Mailing
        fields = ['start_time', 'end_time', 'message', 'recipients']
        widgets = {
            'start_time': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={
                    'class': 'form-control bg-dark text-white border-secondary',
                    'type': 'datetime-local',
                }
            ),
            'end_time': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={
                    'class': 'form-control bg-dark text-white border-secondary',
                    'type': 'datetime-local',
                }
            ),
            'message': forms.Select(attrs={
                'class': 'form-select bg-dark text-white border-secondary',
            }),
            # Галочки вместо Ctrl+клик
            'recipients': forms.CheckboxSelectMultiple(),
        }
        labels = {
            'start_time': 'С какого момента можно отправлять',
            'end_time': 'До какого момента можно отправлять',
            'message': 'Сообщение (письмо)',
            'recipients': 'Получатели (клиенты)',
        }
        help_texts = {
            'start_time': 'Окно, когда разрешена отправка. Можно указать сейчас или будущее.',
            'end_time': 'После этого времени кнопка «Запустить» перестанет работать.',
            'recipients': 'Отметьте галочками, кому отправить письмо.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['start_time'].input_formats = [
            '%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M'
        ]
        self.fields['end_time'].input_formats = [
            '%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M'
        ]
        self.fields['recipients'].widget.attrs.update({
            'class': 'form-check-input',
        })

    def clean_start_time(self):
        start_time = self.cleaned_data.get('start_time')
        if start_time and not self.instance.pk and start_time < timezone.now():
            raise forms.ValidationError('Время начала не может быть в прошлом.')
        return start_time

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        if start_time and end_time and start_time >= end_time:
            raise forms.ValidationError(
                'Время начала должно быть раньше времени окончания.'
            )
        recipients = cleaned_data.get('recipients')
        if recipients is not None and len(recipients) == 0:
            raise forms.ValidationError('Выберите хотя бы одного получателя.')
        return cleaned_data