from django.contrib import admin
from .models import Attempt


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ('attempt_time', 'mailing', 'status', 'server_response_short')
    list_filter = ('status', 'attempt_time')
    search_fields = ('server_response', 'mailing__message__subject')
    ordering = ('-attempt_time',)
    readonly_fields = ('attempt_time',)

    def server_response_short(self, obj):
        if obj.server_response:
            return obj.server_response[:80] + ('...' if len(obj.server_response) > 80 else '')
        return '—'
    server_response_short.short_description = 'Ответ сервера'
