from django.contrib import admin
from .models import Mailing


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = ('id', 'message', 'status', 'start_time', 'end_time', 'recipients_count', 'created_at')
    list_filter = ('status', 'start_time', 'end_time')
    search_fields = ('message__subject',)
    filter_horizontal = ('recipients',)
    readonly_fields = ('status', 'created_at', 'updated_at')
    ordering = ('-created_at',)

    def recipients_count(self, obj):
        return obj.recipients.count()
    recipients_count.short_description = 'Получателей'
